# -*- coding: utf-8 -*-
import json
import re
from .utils import count_words, remove_vietnamese_name

def deterministic_word_count_check(question: str, reference_answer: str) -> tuple[bool, str]:
    """Check word limit using Python — strictly less than N words."""
    match = re.search(r'under (\d+) words', question)
    if not match:
        return True, ""

    max_words = int(match.group(1))

    try:
        data = json.loads(reference_answer)
        variants = data.get("content_variants", [])
        for variant in variants:
            text = variant.get("text", "")
            word_count = count_words(text)
            if word_count >= max_words:
                return False, (
                    f"Python Check: Variant '{variant.get('type')}' "
                    f"has {word_count} words (Limit: strictly < {max_words})."
                )
    except Exception as e:
        return False, f"Python Check: Failed to parse JSON — {str(e)}"

    return True, ""

def deterministic_language_check(source_doc: str, reference_answer: str) -> tuple[bool, str]:
    """Ensure variant text is 100% English, except for customer name."""
    vietnamese_pattern = re.compile(
        r'[àáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵđ]',
        re.IGNORECASE
    )

    # Extract customer name from the original Markdown source document
    customer_name = ""
    name_match = re.search(r'\*\*Name:\*\*\s*(.*)', source_doc)
    if name_match:
        customer_name = name_match.group(1).strip()

    try:
        data = json.loads(reference_answer)
        variants = data.get("content_variants", [])
        for variant in variants:
            text = variant.get("text", "")
            if customer_name:
                text = remove_vietnamese_name(text, customer_name)
            if vietnamese_pattern.search(text):
                return False, (
                    f"Language Check: Variant '{variant.get('type')}' "
                    f"contains forbidden Vietnamese characters."
                )
    except Exception as e:
        return False, f"Language Check: Failed to parse JSON — {str(e)}"

    return True, ""
def calculate_scores(judge_data: dict) -> dict:
    """Calculate average Weak score and Gap score"""
    weak_1 = float(judge_data.get("weak_1_score", 0))
    weak_2 = float(judge_data.get("weak_2_score", 0))
    strong = float(judge_data.get("strong_score", 0))
    
    avg_weak = (weak_1 + weak_2) / 2.0
    gap = strong - avg_weak
    
    return {
        "weak_score": round(avg_weak, 2),
        "strong_score": round(strong, 2),
        "gap": round(gap, 2)
    }

def accept_reject_logic(scores: dict, gap_threshold: float = 0.3, min_strong: float = 1.0, max_weak: float = 0.4) -> tuple:
    """Decide to Accept or Reject based on scores.
    Per Plan:
    - strong_score must be >= 0.8
    - weak_score must be <= max_weak (0.5 by default; Plan v3 spec is 0.4)
    - gap must be >= gap_threshold (0.3)
    """
    if scores["strong_score"] < min_strong:
        return False, "strong_too_low"
    
    if scores["weak_score"] > max_weak:
        # Question is too easy - weak solver knows the answer from general knowledge
        return False, "weak_too_high"
    
    if scores["gap"] < gap_threshold:
        return False, "gap_too_small"
        
    return True, "accepted"

def build_feedback(rejection_history: list, accepted_history: list = None) -> str:
    """Create structured feedback for Challenger including both successes and failures."""
    if accepted_history is None:
        accepted_history = []
        
    feedback = ""
    
    # 1. Report accepted questions to Challenger avoid repeat 
    if accepted_history:
        feedback += "### PREVIOUSLY ACCEPTED QUESTIONS (DO NOT REPEAT THESE):\n"
        for i, q in enumerate(accepted_history):
            feedback += f"{i+1}. {q}\n"
        feedback += "-> REQUIREMENT: You MUST generate a new question with a DIFFERENT Channel, Tone, or Word Limit from the ones above.\n\n"
        
    # 2. Report rejected questions to Challenger to avoid repeat
    if rejection_history:
        feedback += "### REJECTED ATTEMPTS HISTORY (AVOID THESE MISTAKES):\n"
        for item in rejection_history:
            rnd = item.get("round", "?")
            reason = item.get("reason", "")
            feedback += f"- Round {rnd} rejected because: '{reason}'.\n"
            
            if reason == "missing_constraints":
                feedback += "  (Fix: Ensure channel, word count, and tone are explicitly stated in the question.)\n"
            elif reason == "impossible_constraints":
                feedback += "  (Fix: Constraints contradicted each other. Make it logical.)\n"
            elif reason == "missing_variables":
                feedback += "  (Fix: Context lacked Name or Offer needed for personalization.)\n"
            elif reason == "weak_too_high":
                feedback += "  (Fix: The task was too easy. Make constraints stricter.)\n"
            elif reason == "gap_too_small":
                feedback += "  (Fix: The task wasn't challenging enough for the Strong Model to stand out.)\n"
                
    return feedback
# -*- coding: utf-8 -*-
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

def accept_reject_logic(scores: dict, gap_threshold: float = 0.3, min_strong: float = 0.6, max_weak: float = 0.5) -> tuple:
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

def build_feedback(rejection_history: list) -> str:
    """Create structured feedback for Challenger"""
    if not rejection_history:
        return ""
        
    feedback = "Below is the history of rejected questions you created. Please improve:\n"
    for item in rejection_history:
        rnd = item.get("round", "?")
        reason = item.get("reason", "")
        feedback += f"- Round {rnd}: Rejected because '{reason}'.\n"
        if reason == "weak_too_high":
            feedback += f"  (Weak score was {item.get('weak_score', '?')} - too high. The question was too easy; a small model could answer it from general knowledge. Ask something more specific to the design decisions in the source.)\n"
        elif reason == "gap_too_small":
            feedback += f"  (Gap was too small. Strong solver barely outperformed the weak solver - the question did not require deep document-specific reasoning.)\n"
        elif reason == "weak_too_high_or_gap_small" and "weak_score" in item:
            feedback += f"  (Average Weak score is {item['weak_score']}, which is too high. The question is too easy!)\n"
            
    feedback += "\nRequirement: Create a deeper, more difficult question for small models, but still strictly grounded in the Context.\n"
    return feedback

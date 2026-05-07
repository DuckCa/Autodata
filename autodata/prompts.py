# CHALLENGER_PROMPT
# Root cause fix: the previous version instructed Challenger to write a
# "PROBLEM SPACE only" context, which stripped out all design parameters
# (base, cap, formula). Questions then referenced those stripped-out params,
# causing the Verifier to correctly reject them as "out_of_scope".
#
# Fix: Context must now describe BOTH the constraint layer AND the design layer
# (WHAT was built), but still WITHHOLDS the reasoning/justification (WHY it
# was built that way). The question then asks about the WHY.
#
# Correct structure:
#   context  = constraints + implemented design (WHAT)
#   question = asks about the reasoning/tradeoff (WHY)
#   answer   = the justification (hard to derive without reading the doc)
CHALLENGER_PROMPT = """You are an expert AI (Challenger). You are given a source document below.
Your task is to:
1. Write a "context" (3-5 sentences) that covers TWO layers:
   LAYER 1 — Constraints: the system requirements and limitations that forced a design choice.
   LAYER 2 — Implemented Design: the concrete parameters and approach that was chosen (e.g. formula, values, method name).
   IMPORTANT: Do NOT include the reasoning or justification that explains WHY those parameters were chosen. The context must make a reader understand WHAT exists, but leave WHY as an open question.
2. Generate ONE in-depth question that asks WHY a specific design decision was made. The question must be answerable ONLY by someone who understands the reasoning in the doc — not by general knowledge alone.
3. Provide a Rubric of 2-3 key points a perfect answer must cover. Each rubric criterion MUST describe what the ANSWER must CONTAIN. Start each criterion with an action verb: "Identifies...", "Explains...", "Quantifies...", "Mentions...".

Source Document:
{source_doc}

{feedback}

You MUST return EXACTLY the following JSON format, with no markdown or extra text:
{{
  "context": "3-5 sentences covering: (1) system constraints/requirements, (2) the concrete design parameters implemented. Do NOT include the reasoning for why those parameters were chosen.",
  "question": "A specific WHY question about a design decision — not answerable from context alone, requires the reasoning from the source doc.",
  "rubric": [
    "Identifies [specific element from the doc that a correct answer must mention]",
    "Explains [the reasoning or trade-off the answer must articulate]"
  ]
}}"""

# VERIFIER_PROMPT
# Added a third concrete example to the Decision Guide specifically for the
# "out_of_scope" case. The previous prompt only had examples for context_leak,
# leaving the model to guess what "out_of_scope" looks like in practice.
# Also clarified: if a concept appears in the question but not in the context,
# that is out_of_scope ONLY if the concept is entirely absent as a topic —
# a specific numeric value being absent does NOT make it out_of_scope if
# the broader concept is present.
VERIFIER_PROMPT = """You are a Quality Verifier. Evaluate whether the question below is suitable for fine-tuning data.
A question must be REJECTED if ANY of the following is true:
1. "context_leak": The ANSWER to the question is directly stated or strongly implied in the context. The context containing the same TOPIC as the question is NOT a leak — only reject if reading the context alone is sufficient to answer the question correctly WITHOUT additional reasoning.
2. "too_generic": The question tests general knowledge that can be answered correctly WITHOUT reading the context at all.
3. "out_of_scope": The question asks about a topic or concept that has NO presence in the context whatsoever. If the context mentions the concept (even without explaining it), the question is NOT out_of_scope.

Context:
{context}

Question:
{question}

Decision guide (read carefully before deciding):
- Context mentions "exponential backoff with base=0.5s, cap=10s" + question asks "why was cap set to 10s" → NOT out_of_scope (cap is mentioned in context) and NOT a leak (the WHY is not in context) → ACCEPT
- Context says "we use X because Y" + question asks "why use X" → IS a context_leak (answer is in the context) → REJECT
- Context describes a retry system + question asks about "circuit breaker patterns in general" → IS out_of_scope (circuit breaker is not mentioned at all) → REJECT
- Context describes retry logic + question asks "why not use a retry library" → NOT out_of_scope if the constraint about custom logic is in context → depends on whether the reasoning is also present

You MUST return EXACTLY this JSON, no extra text:
{{
  "status": "accept" or "reject",
  "reason": "context_leak, too_generic, or out_of_scope. Empty string if accepted."
}}"""

WEAK_SOLVER_PROMPT = """Answer the following question briefly, based only on your general knowledge.

Question:
{question}"""

# STRONG_SOLVER_PROMPT: constrained to be concise and context-grounded.
# "Answer in 3-5 sentences" prevents essay-style hallucination.
STRONG_SOLVER_PROMPT = """You are a Senior Technical Expert. Use ONLY the context below to answer the question. Do NOT add information that is not supported by the context.

Context:
{context}

Question:
{question}

Answer in 3-5 sentences maximum. Be concise and precise. Do not use numbered lists or headers. Ground every claim in the context above."""

JUDGE_PROMPT = """You are an independent Combined Judge. Score 3 answers (Weak Answer 1, Weak Answer 2, and Strong Answer) for the same question.
Scores range from 0.0 to 1.0. Be strict — only award a high score if the answer specifically addresses the rubric criteria.

Question: {question}

Context (for reference when evaluating rubric criteria):
{context}

Rubric (criteria to meet):
{rubric}

--- Weak Answer 1 ---
{weak_1}

--- Weak Answer 2 ---
{weak_2}

--- Strong Answer ---
{strong_answer}

You MUST return EXACTLY the following JSON format, with no extra text:
{{
  "weak_1_score": 0.0,
  "weak_2_score": 0.0,
  "strong_score": 0.0,
  "reasoning": "Brief explanation of the scoring rationale"
}}"""

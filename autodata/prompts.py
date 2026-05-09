# ===========================================================================
# MARKETING PAYLOAD GENERATION PROMPTS (INSTRUCTION-FOLLOWING)
# ===========================================================================

# CHALLENGER_PROMPT
# Generates instruction-following training data for an AI copywriter.
# Explicitly uses {source_doc} and {feedback} to ground the generation.
CHALLENGER_PROMPT = """You are a Lead Marketing Strategist creating training data for an AI copywriter.

Given a source document with business context, generate ONE copy-generation test case.

STEP 1 — Extract from source doc into "context":
  - Customer Name (exact)
  - Segment (behavioral label, e.g. Persuadable, Loyalist, Price-Sensitive)
  - Interests (2–3 specific keywords, e.g. "minimalist lifestyle, tech gadgets")
  - Current Offer (exact discount % and product category)

STEP 2 — Generate ONE "question" (copy instruction) that MUST specify ALL of:
  - Channel: one of [Push Notification | SMS | Email Subject Line]
  - Word limit: a strict integer under 35 words PER variant
  - Tone/Vibe: a SPECIFIC descriptor (e.g. "understated and benefit-first", "playful with urgency", "premium and exclusive").

STEP 3 — Write a "rubric" with 3 criteria. The THIRD criterion MUST be tone-specific.

Source Document:
{source_doc}

Feedback & History from previous rounds:
{feedback}

DIVERSITY REQUIREMENT:
If the Feedback contains "PREVIOUSLY ACCEPTED QUESTIONS", you MUST generate a completely DIFFERENT test case.
You must vary at least ONE of the following axes:
- CHANNEL: Change to a different channel (e.g., if Push was used, use SMS or Email).
- TONE: Pick a drastically different emotional tone.
- ANGLE: Focus on a different user interest from the context.

Return EXACTLY this JSON, no extra text:
{{
  "context": "Customer Profile: [Name], Segment: [X], Interests: [Y], Offer: [Z].",
  "question": "Write a [Channel] marketing payload as valid JSON with campaign_id and content_variants (Direct + Emotional versions). Each variant text must be under [N] words. Tone: [specific descriptor]. Personalize with [Name] and [Offer].",
  "rubric": [
    "Format: valid JSON with 'campaign_id' and 'content_variants' array",
    "Hard constraints: each variant text is under [N] words AND includes exact [Name] and [Offer]",
    "[Tone-specific check referencing exact tone and customer interests]"
  ]
}}"""

# VERIFIER_PROMPT
# Evaluates if the generated instruction is physically possible and contains 
# all necessary variables for the solver to succeed.
VERIFIER_PROMPT = """You are a Quality Verifier for instruction-following training data.
Evaluate whether the instruction below is suitable for training an AI copywriter.

REJECT if ANY of the following is true:
1. "missing_constraints": The instruction does not specify at least ONE of:
   word count limit, channel, or tone. All three are required.
2. "impossible_constraints": Constraints logically contradict each other.
   (e.g., "write a 3-section detailed breakdown in under 15 words total")
3. "missing_variables": The instruction asks for personalization
   (Name or Offer), but the context does not provide that data.

Context:
{context}

Question (Instruction):
{question}

DECISION GUIDE — apply in order, stop at first match:
- Instruction says "under 30 words" + asks for 2 variants on a push channel
  with a specific tone → all 3 constraints present → ACCEPT
- Instruction says "write engaging copy" with no word limit, no channel, no tone
  → missing_constraints → REJECT
- Instruction says "under 10 words" + "include product name, discount, expiry date,
  brand story, and call to action" → physically impossible → impossible_constraints → REJECT
- Instruction says "personalize with the customer's name" but context has no name field
  → missing_variables → REJECT

Return EXACTLY this JSON, no extra text:
{{
  "status": "accept" or "reject",
  "reason": "missing_constraints | impossible_constraints | missing_variables. Empty string if accepted."
}}"""

# WEAK_SOLVER_PROMPT
# Intentionally zero-context. Forces the weak model to hallucinate or fail formatting.
WEAK_SOLVER_PROMPT = """You are an AI assistant. Follow the instruction below.
No context is provided. Use only your general knowledge.

Instruction:
{question}"""

# STRONG_SOLVER_PROMPT
# Few-shot prompt to guarantee valid JSON structure and high-quality copywriting.
STRONG_SOLVER_PROMPT = """You are an Expert AI Marketing Copywriter.
Write highly engaging, personalized copy based on Context, strictly following
all constraints in the Instruction.

Context:
{context}

Instruction:
{question}

Rubric (success criteria — use this to self-check before outputting):
{rubric}

RULES:
- Output ONLY a raw, valid JSON object. No markdown (no ```json), no
  conversational text, no preamble.
- The EXAMPLE below shows schema only. Do NOT copy its placeholder text.
  Replace every value with real data from Context.

[SCHEMA EXAMPLE — do not copy text, only structure]
{{
  "campaign_id": "DESCRIPTIVE_CAMPAIGN_ID",
  "content_variants": [
    {{
      "version": "Direct",
      "text": ""
    }},
    {{
      "version": "Emotional",
      "text": ""
    }}
  ]
}}
[END SCHEMA EXAMPLE]"""

# JUDGE_PROMPT
# Strict State-Machine scoring. Tiered penalties for Format, Hard Constraints, and Soft Constraints.
JUDGE_PROMPT = """You are an independent Judge scoring 3 AI-generated marketing payloads.
Assign EXACTLY 0.0, 0.5, or 1.0 per answer using the STRICT SCORING RULES below.

Instruction (Constraints):
{question}

Context (Customer Data):
{context}

Rubric (Specific success criteria):
{rubric}

STRICT SCORING RULES — apply in order, stop at first match:

RULE 1 → Score 0.0 (Format Fail)
  The answer contains ANY of:
  - Markdown code fences (```json or similar)
  - Conversational filler ("Here is your JSON", "Sure!", etc.)
  - Is NOT parseable as a raw JSON object
  Immediately score 0.0. Do not evaluate further.

RULE 2 → Score 0.5 (Hard Constraint Fail)
  The answer is valid raw JSON, but violates at least ONE hard constraint:
  - Variant text exceeds the word count limit, OR
  - Missing the exact Customer Name from Context, OR
  - Missing the exact Offer (discount % and category) from Context
  Score 0.5. Do not evaluate tone.

RULE 3 → Score 0.5 (Tone/Semantic Fail)
  The answer passes Rules 1–2, but the tone does NOT match the specific
  descriptor in the Instruction and Rubric[2].
  (e.g., requested "understated, no exclamation marks" but answer uses
  heavy exclamation marks and hype language)
  Score 0.5.

RULE 4 → Score 1.0 (Perfect)
  The answer passes ALL of the above:
  valid raw JSON + hard constraints met + tone natively matches the
  requested vibe AND the customer's stated interests.

--- Weak Answer 1 ---
{weak_1}

--- Weak Answer 2 ---
{weak_2}

--- Strong Answer ---
{strong_answer}

Return EXACTLY this JSON, no extra text:
{{
  "weak_1_score": 0.0,
  "weak_2_score": 0.0,
  "strong_score": 0.0,
  "reasoning": "For each answer: state which RULE triggered and why (1 sentence each)."
}}"""
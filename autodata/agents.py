import json
import urllib.request
import urllib.error
from .prompts import CHALLENGER_PROMPT, VERIFIER_PROMPT, WEAK_SOLVER_PROMPT, STRONG_SOLVER_PROMPT, JUDGE_PROMPT
from .utils import strip_markdown_json

# ---------------------------------------------------------------------------
# Backend configuration
# ---------------------------------------------------------------------------

# Strong roles (Challenger, Verifier, Strong Solver, Judge)
# -> DS2API relay at :5001 -- OpenAI-compatible /v1/chat/completions
DS2API_BASE_URL = "http://localhost:6011"
DS2API_KEY      = "your-api-key-1"   # Must match config.json -> keys[]
DS2API_MODEL    = "deepseek-v4-flash"  # Switch to "deepseek-v4-pro" for higher quality

# Weak Solver -- local Ollama with a genuinely small model.
# Using a real small model (not a big model pretending to be weak) is critical
# to maintain an authentic capability gap in the generated dataset.
OLLAMA_BASE_URL   = "http://localhost:11434"
OLLAMA_WEAK_MODEL = "llama3.2:1b"

# ---------------------------------------------------------------------------
# Test fixtures (used with --test flag; no live API calls)
# ---------------------------------------------------------------------------

TEST_FIXTURES = {
    "context": "The retry request module uses exponential backoff with jitter. Base=0.5s, cap=10s, max=4. Only retries on [429, 500, 502, 503, 504].",
    "question": "Why was a cap of 10s chosen for the retry backoff instead of a larger value?",
    "rubric": [
        "Mentions the 30s timeout budget",
        "Explains that 4 attempts with a max of 10s each will always stay under the timeout threshold"
    ],
    "weak_answer_1": "10s was chosen so that requests don't run too long and waste system resources.",
    "weak_answer_2": "A cap of 10s keeps the total time under the 30s timeout.",
    "strong_answer": "The 10s cap was chosen because the total timeout budget for a single request chain is 30 seconds. Combined with max_attempts=4, each attempt has an average of 7.5s. By capping at 10s, even in the worst case (all 4 attempts fail), the total wait time will not exceed 30s, preventing the process from hanging indefinitely."
}

# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def call_ds2api(prompt: str, temperature: float = 0.7, json_format: bool = False) -> str:
    """Call DS2API (OpenAI-compatible /v1/chat/completions) for all strong roles.

    DS2API relays the request to DeepSeek Web -- no local VRAM needed.
    Uses the globally configured DS2API_MODEL (flash or pro).
    """
    payload = {
        "model": DS2API_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "temperature": temperature,
    }
    if json_format:
        payload["response_format"] = {"type": "json_object"}

    try:
        req = urllib.request.Request(
            f"{DS2API_BASE_URL}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {DS2API_KEY}",
            },
        )
        with urllib.request.urlopen(req, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"[Error] DS2API call failed (model={DS2API_MODEL}): {e}")
        return "{}" if json_format else ""


def call_ollama_weak(prompt: str) -> str:
    """Call local Ollama with llama3.2:1b for the Weak Solver role.

    Ollama native API at /api/generate.
    Prerequisite -- model must be pulled first:
        ollama pull llama3.2:1b
    """
    payload = {
        "model": OLLAMA_WEAK_MODEL,
        "prompt": prompt,
        "stream": False,
        "temperature": 0.7,
    }
    try:
        req = urllib.request.Request(
            f"{OLLAMA_BASE_URL}/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result.get("response", "").strip()
    except Exception as e:
        print(f"[Error] Ollama weak solver call failed (model={OLLAMA_WEAK_MODEL}): {e}")
        return ""


# ---------------------------------------------------------------------------
# Agent class
# ---------------------------------------------------------------------------

class AutodataAgents:
    """Orchestrates all agent roles using the Hybrid backend strategy.

    Strong roles -> DS2API (:5001) -> DeepSeek V4 Flash/Pro (web relay)
    Weak Solver  -> Ollama  (:11434) -> llama3.2:1b (local, genuinely small)
    """

    def __init__(self, use_fixtures: bool = False):
        self.use_fixtures = use_fixtures

    # ------------------------------------------------------------------
    # Challenger -- generates context + question + rubric
    # Backend: DS2API (strong role)
    # ------------------------------------------------------------------

    def generate_question(self, source_doc: str, feedback: str = "") -> dict:
        """Challenger receives the full source doc and returns context + question + rubric."""
        if self.use_fixtures:
            return {
                "context": TEST_FIXTURES["context"],
                "question": TEST_FIXTURES["question"],
                "rubric": TEST_FIXTURES["rubric"],
            }

        fb_text = f"\nNote from previous rejected attempt:\n{feedback}" if feedback else ""
        prompt = CHALLENGER_PROMPT.format(source_doc=source_doc, feedback=fb_text)

        resp = call_ds2api(prompt, temperature=0.7, json_format=True)
        try:
            return json.loads(resp)
        except Exception as e:
            print(f"[Debug] Challenger JSON parse failed: {e}")
            print(f"[Debug] Raw response: {resp[:300]}")
            return {"context": "", "question": "", "rubric": []}

    # ------------------------------------------------------------------
    # Quality Verifier -- checks context_leak / too_generic / out_of_scope
    # Backend: DS2API (strong role, deterministic)
    # ------------------------------------------------------------------

    def verify_question(self, context: str, question: str) -> dict:
        if self.use_fixtures:
            return {"status": "accept", "reason": ""}

        prompt = VERIFIER_PROMPT.format(context=context, question=question)
        resp = call_ds2api(prompt, temperature=0.0, json_format=True)
        try:
            result = json.loads(resp)
            if result.get("status") == "reject":
                print(f"[Debug] Verifier rejected. Reason: {result.get('reason')}")
                print(f"[Debug] Context sent to verifier:\n  {context}")
            return result
        except Exception as e:
            print(f"[Debug] Verifier JSON parse failed: {e}")
            print(f"[Debug] Raw response: {resp[:300]}")
            return {"status": "reject", "reason": "Failed to parse JSON"}

    # ------------------------------------------------------------------
    # Weak Solver -- answers WITHOUT context (tests general knowledge only)
    # Backend: Ollama + llama3.2:1b (genuinely small local model)
    # Called TWICE independently per round to get 2 samples
    # ------------------------------------------------------------------

    def generate_weak_answer(self, question: str) -> str:
        if self.use_fixtures:
            if not hasattr(self, "_weak_call_count"):
                self._weak_call_count = 0
            self._weak_call_count += 1
            return (
                TEST_FIXTURES["weak_answer_1"]
                if self._weak_call_count % 2 == 1
                else TEST_FIXTURES["weak_answer_2"]
            )

        prompt = WEAK_SOLVER_PROMPT.format(question=question)
        raw = call_ollama_weak(prompt)
        return strip_markdown_json(raw)

    # ------------------------------------------------------------------
    # Strong Solver -- answers WITH Challenger-generated context
    # Backend: DS2API (strong role, temperature=0 for determinism)
    # ------------------------------------------------------------------

    def generate_strong_answer(self, question: str, context: str = "", rubric: list = None) -> str:
        if rubric is None:
            rubric = []
        rubric_str = "\n".join([f"- {r}" for r in rubric])

        prompt = STRONG_SOLVER_PROMPT.format(
            question=question,
            context=context,
            rubric=rubric_str
        )
        raw = call_ds2api(prompt, temperature=0.0)
        return strip_markdown_json(raw)

    # ------------------------------------------------------------------
    # Combined Judge -- scores all 3 answers against the rubric in one call
    # Backend: DS2API (strong role, temperature=0 for consistency)
    # ------------------------------------------------------------------

    def judge_answers(
        self,
        question: str,
        rubric: list,
        weak_1: str,
        weak_2: str,
        strong_answer: str,
        context: str = "",
    ) -> dict:
        # Strip markdown from all answers before judge
        weak_1 = strip_markdown_json(weak_1)
        weak_2 = strip_markdown_json(weak_2)
        strong_answer = strip_markdown_json(strong_answer)

        if self.use_fixtures:
            return {
                "weak_1_score": 0.4,
                "weak_2_score": 0.6,
                "strong_score": 0.95,
                "reasoning": "Strong answer covers all rubric criteria. Weak 2 only addresses one point. Weak 1 is too generic.",
            }

        rubric_str = "\n".join([f"- {r}" for r in rubric])
        prompt = JUDGE_PROMPT.format(
            question=question,
            rubric=rubric_str,
            context=context,
            weak_1=weak_1,
            weak_2=weak_2,
            strong_answer=strong_answer,
        )

        resp = call_ds2api(prompt, temperature=0.0, json_format=True)
        print(f"[Debug] Judge raw response: {resp[:500]}")
        if not resp:
            print(f"[Debug] Judge returned empty response (possible timeout or API error)")
            return {
                "weak_1_score": 0.0,
                "weak_2_score": 0.0,
                "strong_score": 0.0,
                "reasoning": "Empty response",
            }
        try:
            data = json.loads(resp)
            required_keys = {"weak_1_score", "weak_2_score", "strong_score"}
            if not required_keys.issubset(data.keys()):
                print(f"[Debug] Judge response missing keys. Got: {list(data.keys())}")
                return {
                    "weak_1_score": 0.0,
                    "weak_2_score": 0.0,
                    "strong_score": 0.0,
                    "reasoning": "Missing required keys",
                }
            return data
        except Exception as e:
            print(f"[Debug] Judge JSON parse failed: {e}")
            return {
                "weak_1_score": 0.0,
                "weak_2_score": 0.0,
                "strong_score": 0.0,
                "reasoning": "Parse failed",
            }


# ---------------------------------------------------------------------------
# Self-test entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    if "--test" in sys.argv:
        print("Running tests with fixtures (no live API calls)...")
        agent = AutodataAgents(use_fixtures=True)

        q_data = agent.generate_question(TEST_FIXTURES["context"])
        print("Question Generation:", q_data)

        v_data = agent.verify_question(TEST_FIXTURES["context"], q_data["question"])
        print("Verifier:", v_data)

        w1 = agent.generate_weak_answer(q_data["question"])
        w2 = agent.generate_weak_answer(q_data["question"])
        print("Weak Answers:", w1, "|", w2)

        s_ans = agent.generate_strong_answer(q_data["question"])
        print("Strong Answer:", s_ans)

        j_data = agent.judge_answers(q_data["question"], q_data["rubric"], w1, w2, s_ans)
        print("Judge Data:", j_data)

    elif "--ping" in sys.argv:
        # Quick connectivity check -- tests both backends with a live call
        print("Pinging DS2API (strong backend)...")
        r = call_ds2api("Reply with the single word: OK", temperature=0.0)
        print(f"  DS2API response: {r!r}")

        print("Pinging Ollama (weak backend)...")
        r = call_ollama_weak("Reply with the single word: OK")
        print(f"  Ollama response: {r!r}")
"""Google Gemini LLM integration for dynamic interview questions, follow-ups, and evaluation."""

import json
import os
import re
import socket
import urllib.error
import urllib.request
import uuid
from typing import Any, Optional

from dotenv import load_dotenv

from evaluator import WEIGHTS, evaluate_answer as rule_based_evaluate
from questions import are_questions_similar, is_followup_duplicate

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
DEFAULT_TIMEOUT_SECONDS = 10

DIFFICULTY_FOR_LLM: dict[str, str] = {
    "Beginner": "Easy",
    "Intermediate": "Medium",
    "Advanced": "Hard",
}


class LLMUnavailableError(RuntimeError):
    """Raised when the Gemini API key is missing or the API call/response fails."""


def get_gemini_api_key() -> str:
    """Return the configured Gemini API key from environment variables."""
    return (os.environ.get("GEMINI_API_KEY") or "").strip()


def get_gemini_model() -> str:
    """Return the configured Gemini model name from environment variables."""
    return (os.environ.get("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL


def is_llm_configured() -> bool:
    """Return True when a non-placeholder Gemini API key is configured."""
    key = get_gemini_api_key()
    return bool(key) and key != "your-gemini-api-key-here"


def map_difficulty_for_llm(difficulty: str) -> str:
    """Map UI difficulty labels (Beginner/Intermediate/Advanced) to Easy/Medium/Hard."""
    return DIFFICULTY_FOR_LLM.get(difficulty, difficulty)


def _strip_json_fences(raw_text: str) -> str:
    cleaned = (raw_text or "").strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _call_gemini_json(
    prompt: str,
    *,
    temperature: float = 0.4,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
) -> Any:
    """Send a JSON-mode request to the Gemini API and return parsed JSON."""
    api_key = get_gemini_api_key()
    if not api_key or api_key == "your-gemini-api-key-here":
        raise LLMUnavailableError("GEMINI_API_KEY is not configured.")

    model = get_gemini_model()
    endpoint = f"{GEMINI_API_BASE}/{model}:generateContent"
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": temperature,
        },
    }).encode("utf-8")

    req = urllib.request.Request(
        endpoint,
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw_body = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        raise LLMUnavailableError(f"Gemini API HTTP error ({exc.code}).") from exc
    except (urllib.error.URLError, TimeoutError, socket.timeout, OSError) as exc:
        raise LLMUnavailableError(f"Gemini API network/timeout error: {exc}") from exc

    try:
        envelope = json.loads(raw_body)
        candidates = envelope.get("candidates") or []
        parts = candidates[0]["content"]["parts"]
        text_out = parts[0]["text"]
        return json.loads(_strip_json_fences(text_out))
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise LLMUnavailableError("Gemini API returned an invalid JSON payload.") from exc


def _normalize_question_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def _normalize_concepts(raw_concepts: Any) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    if not isinstance(raw_concepts, list):
        return normalized
    for item in raw_concepts[:4]:
        if isinstance(item, dict):
            label = str(item.get("label") or "").strip()
            terms = [str(t).strip().lower() for t in (item.get("terms") or []) if str(t).strip()]
            if label and terms:
                normalized.append({"label": label, "terms": terms[:6]})
        elif isinstance(item, str) and item.strip():
            label = item.strip()
            words = [w.lower() for w in re.findall(r"[a-zA-Z0-9_+#]+", label) if len(w) > 2]
            if words:
                normalized.append({"label": label, "terms": words[:5]})
    return normalized


def _build_question_record(
    raw_item: dict[str, Any],
    job_role: str,
    difficulty: str,
    *,
    is_followup: bool = False,
) -> Optional[dict[str, Any]]:
    text = re.sub(r"\s+", " ", str(raw_item.get("text") or "").strip())
    if len(text) < 15:
        return None
    if text[-1] not in ".?!":
        text += "?"

    raw_cat = str(raw_item.get("category") or "Technical").strip().lower()
    category = "HR" if "hr" in raw_cat or "behavior" in raw_cat else "Technical"

    keywords = [
        str(k).strip().lower()
        for k in (raw_item.get("topic_keywords") or [])
        if str(k).strip()
    ][:7]
    if not keywords:
        keywords = [w.lower() for w in re.findall(r"[a-zA-Z0-9_+#]+", text) if len(w) > 3][:5]

    concepts = _normalize_concepts(raw_item.get("concepts"))
    if not concepts:
        concepts = [{"label": kw.title(), "terms": [kw]} for kw in keywords[:3]]

    ideal_hint = str(
        raw_item.get("ideal_hint")
        or "Explain the core idea clearly and give one practical example."
    ).strip()

    prefix = "llm_fu_" if is_followup else "llm_"
    return {
        "id": f"{prefix}{uuid.uuid4().hex[:10]}",
        "role": job_role,
        "difficulty": difficulty,
        "category": category,
        "text": text,
        "topic_keywords": keywords,
        "concepts": concepts,
        "ideal_hint": ideal_hint,
        "source": "llm",
        "is_followup": is_followup,
    }


def _format_skills_text(skills: Any) -> str:
    if not skills:
        return ""
    if isinstance(skills, str):
        return ", ".join(s.strip() for s in re.split(r"[,;/|\n]+", skills) if s.strip())
    if isinstance(skills, (list, tuple, set)):
        return ", ".join(str(s).strip() for s in skills if str(s).strip())
    return ""


def generate_interview_questions(
    job_role: str,
    difficulty: str,
    num_questions: int,
    exclude_texts: Optional[list[str]] = None,
    skills: Any = None,
) -> list[dict[str, Any]]:
    """
    Dynamically generate unique, non-repeating role-specific Technical + HR interview
    questions via Gemini, checking semantic similarity and retrying automatically if
    duplicates or paraphrases are returned.

    Raises LLMUnavailableError if generation fails or returns unusable output.
    """
    llm_level = map_difficulty_for_llm(difficulty)
    hr_count = 1 if num_questions <= 5 else 2
    tech_count = max(1, num_questions - hr_count)
    skills_str = _format_skills_text(skills)
    prior_blocked = [t.strip() for t in (exclude_texts or []) if t and t.strip()]

    def _request_batch(count: int, blocked: list[str], temp: float) -> list[dict[str, Any]]:
        blocked_section = ""
        if blocked:
            sample_blocked = "\n".join(f"- {q}" for q in blocked[:25])
            blocked_section = (
                "Previously Asked / Blocked Questions (do NOT repeat, rephrase, or ask the same narrow topic):\n"
                f"{sample_blocked}\n\n"
            )
        skills_section = f"Candidate Skills / Focus Areas: {skills_str}\n" if skills_str else ""

        prompt = (
            "You are a professional technical and HR interviewer for COGNIFY AI.\n"
            f"Generate exactly {count} unique mock interview questions for the job role '{job_role}' "
            f"at '{llm_level}' difficulty.\n"
            f"{skills_section}"
            f"Target mix: roughly {tech_count} Technical question(s) and {hr_count} HR/behavioral question(s) relevant to '{job_role}'.\n\n"
            f"{blocked_section}"
            "Strict Requirements:\n"
            "- Cover distinct topics and concepts across different areas of the role.\n"
            "- Use simple, clear, natural Indian English suitable for students.\n"
            "- Keep each question to 1 or 2 short sentences.\n"
            "- Every question must be completely unique (no repeats or slightly reworded versions of another question).\n"
            "Return a JSON object with this exact shape:\n"
            "{\n"
            '  "questions": [\n'
            "    {\n"
            '      "category": "Technical" or "HR",\n'
            '      "text": "Simple interview question?",\n'
            '      "topic_keywords": ["keyword1", "keyword2", "keyword3"],\n'
            '      "concepts": [\n'
            '        {"label": "Core concept name", "terms": ["term1", "term2"]}\n'
            "      ],\n"
            '      "ideal_hint": "One short sentence summarizing a strong answer."\n'
            "    }\n"
            "  ]\n"
            "}\n"
        )
        data = _call_gemini_json(prompt, temperature=temp)
        raw_list = data.get("questions") if isinstance(data, dict) else data
        if not isinstance(raw_list, list):
            raise LLMUnavailableError("Gemini response missing questions list.")
        return raw_list

    seen_keys: set[str] = set()
    results: list[dict[str, Any]] = []
    duplicates_filtered = False

    def _accept_items(raw_items: list[dict[str, Any]]) -> None:
        nonlocal duplicates_filtered
        for raw_item in raw_items:
            if not isinstance(raw_item, dict):
                continue
            rec = _build_question_record(raw_item, job_role, difficulty, is_followup=False)
            if not rec:
                continue
            norm_key = _normalize_question_key(rec["text"])
            is_dup = norm_key in seen_keys
            if not is_dup:
                is_dup = any(
                    are_questions_similar(
                        rec["text"],
                        existing["text"],
                        rec.get("topic_keywords"),
                        existing.get("topic_keywords"),
                    )
                    for existing in results
                )
            if not is_dup and prior_blocked:
                is_dup = any(
                    are_questions_similar(rec["text"], prior_q)
                    for prior_q in prior_blocked
                )
            if is_dup:
                duplicates_filtered = True
                continue
            seen_keys.add(norm_key)
            results.append(rec)
            if len(results) >= num_questions:
                break

    _accept_items(_request_batch(num_questions, prior_blocked, temp=0.65))

    # Automatically generate replacement questions if duplicates reduced the count below num_questions
    if len(results) < num_questions and duplicates_filtered:
        needed = min(num_questions - len(results) + 2, 8)
        updated_blocked = [q["text"] for q in results] + prior_blocked
        try:
            retry_items = _request_batch(needed, updated_blocked, temp=0.8)
            _accept_items(retry_items)
        except LLMUnavailableError:
            pass

    if not results:
        raise LLMUnavailableError("Gemini returned zero valid unique interview questions.")
    return results


def generate_followup_question(
    job_role: str,
    difficulty: str,
    previous_question: dict[str, Any],
    previous_answer: str,
    already_asked_texts: list[str],
) -> Optional[dict[str, Any]]:
    """
    Generate one contextual follow-up question based on the candidate's previous answer.

    Returns None if the candidate gave no substantive input or if the API fails/repeats.
    """
    if len((previous_answer or "").split()) < 6:
        return None

    llm_level = map_difficulty_for_llm(difficulty)
    asked_block = "\n".join(f"- {q}" for q in already_asked_texts)
    prompt = (
        "You are a professional interviewer for COGNIFY AI conducting a live follow-up.\n"
        f"Job Role: {job_role}\n"
        f"Difficulty: {llm_level}\n"
        f"Previous Question: {previous_question.get('text', '')}\n"
        f"Candidate's Answer: {previous_answer}\n\n"
        f"Already Asked Questions (do NOT repeat or paraphrase these):\n{asked_block}\n\n"
        "Generate ONE clear, short follow-up interview question directly connected to the candidate's answer "
        "(either probing an incomplete detail, verifying depth, or asking a practical scenario).\n"
        "Use simple, friendly English in 1 or 2 short sentences.\n"
        "Return a JSON object:\n"
        "{\n"
        '  "category": "Technical" or "HR",\n'
        '  "text": "Follow-up question?",\n'
        '  "topic_keywords": ["keyword1", "keyword2", "keyword3"],\n'
        '  "concepts": [{"label": "Expected point", "terms": ["term1", "term2"]}],\n'
        '  "ideal_hint": "One short sentence summarizing what a strong follow-up answer includes."\n'
        "}\n"
    )

    try:
        data = _call_gemini_json(prompt, temperature=0.5, timeout=7)
    except LLMUnavailableError:
        return None

    if not isinstance(data, dict):
        return None

    rec = _build_question_record(data, job_role, difficulty, is_followup=True)
    if not rec:
        return None

    new_key = _normalize_question_key(rec["text"])
    existing_keys = {_normalize_question_key(q) for q in already_asked_texts}
    if new_key in existing_keys:
        return None
    if any(is_followup_duplicate(rec["text"], existing) for existing in already_asked_texts):
        return None
    return rec


def _clamp_score(value: Any) -> float:
    try:
        num = float(value)
    except (TypeError, ValueError):
        return 0.0
    return round(max(0.0, min(100.0, num)), 1)


def _clean_short_sentences(items: Any, max_items: int) -> list[str]:
    cleaned: list[str] = []
    if not isinstance(items, list):
        return cleaned
    for item in items:
        s = re.sub(r"\s+", " ", str(item or "").strip())
        if not s:
            continue
        first = re.split(r"(?<=[.!?])\s+", s, maxsplit=1)[0].strip()
        if first and first[-1] not in ".!?":
            first += "."
        if first and first not in cleaned:
            cleaned.append(first)
        if len(cleaned) >= max_items:
            break
    return cleaned


def evaluate_answer_with_llm(
    question: dict[str, Any],
    raw_answer: str,
) -> dict[str, Any]:
    """
    Evaluate a candidate's answer using Google Gemini while keeping strict 30/30/20/20 weighting.

    Raises LLMUnavailableError on missing API key, timeout, API failure, or invalid response.
    """
    answer = (raw_answer or "").strip()
    words = re.findall(r"[a-z0-9_+#*]+(?:'[a-z]+)?", answer.lower())
    word_count = len(words)

    if word_count < 3:
        result = rule_based_evaluate(question, answer)
        result["sample_answer"] = ""
        result["evaluation_source"] = "rule_based"
        return result

    llm_level = map_difficulty_for_llm(str(question.get("difficulty") or "Intermediate"))
    expected_concepts = [c.get("label", "") for c in question.get("concepts", []) if isinstance(c, dict)]
    concepts_str = ", ".join(c for c in expected_concepts if c) or ", ".join(question.get("topic_keywords", []))

    prompt = (
        "You are an expert technical and HR interview evaluator for COGNIFY AI.\n"
        "Evaluate the candidate's answer strictly, fairly, and independently across the 0-100 scale.\n\n"
        f"Job Role: {question.get('role', 'Software Developer')}\n"
        f"Difficulty: {llm_level}\n"
        f"Category: {question.get('category', 'Technical')}\n"
        f"Question: {question.get('text', '')}\n"
        f"Key Concepts to Check: {concepts_str}\n"
        f"Candidate's Answer: {answer}\n\n"
        "Strict Scoring Rules:\n"
        "- Do NOT give high scores (above 40) to irrelevant, empty, non-answer ('I don't know'), or factually wrong answers.\n"
        "- Do NOT maintain an artificial minimum score of 60.\n"
        "- Score bands: 0-40 Poor, 41-60 Needs Improvement, 61-75 Average, 76-85 Good, 86-100 Excellent.\n"
        "- Evaluate 4 independent scores from 0 to 100:\n"
        "  * relevance: Does it directly answer the question?\n"
        "  * coverage: Technical correctness and completeness of key concepts.\n"
        "  * structure: Logical organization, reasoning, and examples (must stay low if wrong/off-topic).\n"
        "  * clarity: Clear, concise wording (must stay low if off-topic or meaningless).\n\n"
        "Feedback Rules (use simple English, short direct sentences):\n"
        "- positive_points: 2 to 3 short one-sentence strengths based on what the student actually said.\n"
        "- improvements: 1 to 2 short one-sentence points noting what is missing or incorrect.\n"
        "- suggestion: 1 short practical sentence on how to improve.\n"
        "- sample_answer: A clear, concise improved answer (2 to 4 short sentences).\n"
        "- summary: 1 short overall sentence.\n\n"
        "Return ONLY valid JSON with these exact keys:\n"
        "{\n"
        '  "relevance": 0,\n'
        '  "coverage": 0,\n'
        '  "structure": 0,\n'
        '  "clarity": 0,\n'
        '  "covered_concepts": ["..."],\n'
        '  "missing_concepts": ["..."],\n'
        '  "positive_points": ["..."],\n'
        '  "improvements": ["..."],\n'
        '  "suggestion": "...",\n'
        '  "sample_answer": "...",\n'
        '  "summary": "..."\n'
        "}\n"
    )

    data = _call_gemini_json(prompt, temperature=0.2)
    if not isinstance(data, dict):
        raise LLMUnavailableError("Gemini evaluation response is not a JSON object.")

    for required_key in ("relevance", "coverage", "structure", "clarity"):
        if required_key not in data:
            raise LLMUnavailableError(f"Gemini evaluation missing required field: {required_key}")

    relevance = _clamp_score(data.get("relevance"))
    coverage = _clamp_score(data.get("coverage"))
    structure = _clamp_score(data.get("structure"))
    clarity = _clamp_score(data.get("clarity"))

    overall_score = round(
        WEIGHTS["relevance"] * relevance
        + WEIGHTS["coverage"] * coverage
        + WEIGHTS["structure"] * structure
        + WEIGHTS["clarity"] * clarity,
        1,
    )

    covered = [str(x).strip() for x in (data.get("covered_concepts") or []) if str(x).strip()][:5]
    missing = [str(x).strip() for x in (data.get("missing_concepts") or []) if str(x).strip()][:5]

    positive_points = _clean_short_sentences(data.get("positive_points"), 3)
    if not positive_points:
        positive_points = ["You responded to the interview question."]

    improvements = _clean_short_sentences(data.get("improvements"), 2)
    if not improvements:
        improvements = ["Add one specific example to strengthen your answer."]

    suggestion_list = _clean_short_sentences([data.get("suggestion")], 1)
    suggestion = suggestion_list[0] if suggestion_list else "Practice explaining core concepts step by step with an example."

    sample_answer = re.sub(r"\s+", " ", str(data.get("sample_answer") or "").strip())
    summary_list = _clean_short_sentences([data.get("summary")], 1)
    summary = summary_list[0] if summary_list else f"Scored {overall_score}% overall."

    return {
        "relevance": relevance,
        "coverage": coverage,
        "structure": structure,
        "clarity": clarity,
        "overall_score": overall_score,
        "covered_concepts": covered,
        "missing_concepts": missing,
        "positive_points": positive_points,
        "improvements": improvements,
        "suggestion": suggestion,
        "sample_answer": sample_answer,
        "summary": summary,
        "word_count": word_count,
        "evaluation_source": "llm",
    }

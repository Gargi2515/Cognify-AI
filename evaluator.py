"""Transparent rule-based evaluation and scoring engine for spoken/typed answers.

Criteria and weights:
- Relevance: 30%
- Coverage:  30%
- Structure: 20%
- Clarity:   20%
"""

import re
from typing import Any

WEIGHTS = {
    "relevance": 0.30,
    "coverage": 0.30,
    "structure": 0.20,
    "clarity": 0.20,
}

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but", "by",
    "can", "could", "did", "do", "does", "doing", "for", "from", "had", "has",
    "have", "having", "he", "her", "here", "hers", "him", "his", "how", "i",
    "if", "in", "into", "is", "it", "its", "just", "me", "more", "most", "my",
    "no", "nor", "not", "of", "on", "once", "only", "or", "other", "our",
    "out", "over", "own", "same", "she", "should", "so", "some", "such",
    "than", "that", "the", "their", "them", "then", "there", "these", "they",
    "this", "those", "through", "to", "too", "under", "until", "up", "very",
    "was", "we", "were", "what", "when", "where", "which", "while", "who",
    "whom", "why", "will", "with", "would", "you", "your",
}

FILLER_PHRASES = [
    "you know",
    "sort of",
    "kind of",
    "i mean",
    "to be honest",
    "at the end of the day",
]

FILLER_WORDS = {
    "um", "uh", "er", "ah", "hmm", "like", "basically", "actually", "literally",
    "stuff", "things", "whatever", "anyway",
}

STRUCTURE_CONNECTORS = [
    "first", "firstly", "second", "secondly", "third", "finally", "in summary",
    "to summarize", "in conclusion", "because", "therefore", "thus", "hence",
    "however", "whereas", "while", "although", "in contrast", "on the other hand",
    "additionally", "moreover", "furthermore", "meanwhile", "consequently",
]

EXAMPLE_MARKERS = [
    "for example", "for instance", "such as", "e.g.", "like when", "suppose",
    "consider", "in practice", "real world", "real-world", "use case",
    "scenario", "say we have",
]

NON_ANSWER_PHRASES = [
    "i don't know", "i do not know", "don't know", "do not know",
    "no idea", "not sure", "i'm not sure", "i am not sure",
    "skip this", "no answer", "nothing to say", "can't answer", "cannot answer",
]

GENERIC_ROLE_TOPICS = {
    "python", "java", "sql", "web", "css", "html", "cloud",
    "database", "data", "software", "security", "system", "model", "ai", "llm",
}

FACT_CONTRADICTIONS: list[tuple[str, tuple[str, ...], str]] = [
    ("list", ("immutable", "cannot change", "cannot be changed", "cannot modify", "read only", "read-only"), "Lists in Python are mutable, not immutable."),
    ("tuple", ("mutable", "can be modified", "can change elements", "append items"), "Tuples in Python are immutable, not mutable."),
    ("stack", ("fifo", "first in first out", "first-in first-out"), "A stack follows LIFO, not FIFO."),
    ("queue", ("lifo", "last in last out", "last-in first-out"), "A queue follows FIFO, not LIFO."),
    (
        "shallow copy",
        (
            "recursive copy", "completely independent copy", "clones nested",
            "independent nested", "independently", "duplicates nested", "deep cloning",
        ),
        "A shallow copy shares nested references rather than deep cloning.",
    ),
    (
        "deep copy",
        (
            "shares nested", "same nested reference", "copies one reference",
            "only copies one reference", "shares references", "one reference",
        ),
        "A deep copy clones nested objects independently.",
    ),
    ("authentication", ("checks permissions", "user permissions only"), "Authentication verifies identity; authorization checks permissions."),
    ("authorization", ("verifies identity", "who the user is"), "Authorization checks permissions; authentication verifies identity."),
]

NEGATION_WORDS = {"not", "never", "cannot", "can't", "cant", "doesn't", "doesnt", "isn't", "isnt", "without", "unlike", "neither", "nor"}


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _tokenize_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_+#*]+(?:'[a-z]+)?", text.lower())


def _simple_stem(word: str) -> str:
    """Lightweight suffix normalization for matching word variants cleanly."""
    if len(word) <= 4:
        return word
    for suffix in ("ingly", "edly", "ation", "ment", "ness", "ities", "ity", "ing", "ies", "ied", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            if suffix == "ies":
                return word[:-3] + "y"
            if suffix == "ied":
                return word[:-3] + "y"
            if suffix == "es":
                stem = word[:-2]
                if stem.endswith(("s", "x", "z", "sh", "ch")):
                    return stem
                continue
            return word[: -len(suffix)]
    return word


def _split_sentences(text: str) -> list[str]:
    parts = [s.strip() for s in re.split(r"[.!?]+|\n+", text) if s.strip()]
    return parts


def _detect_technical_inaccuracies(norm_answer: str) -> list[str]:
    """Detect clear affirmative technical contradictions within a single clause."""
    clauses = [
        c.strip()
        for c in re.split(r"[.!?;,]+|\b(?:while|whereas|but|however|unlike|instead of)\b", norm_answer)
        if c.strip()
    ]
    warnings: list[str] = []
    for clause in clauses:
        clause_tokens = set(_tokenize_words(clause))
        if clause_tokens & NEGATION_WORDS:
            continue
        for subject, wrong_props, note in FACT_CONTRADICTIONS:
            if not re.search(rf"\b{re.escape(subject)}\b", clause):
                continue
            for prop in wrong_props:
                if re.search(rf"\b{re.escape(prop)}\b", clause) and note not in warnings:
                    warnings.append(note)
                    break
    return warnings


def _term_in_answer(term: str, norm_answer: str, answer_stems: set[str]) -> bool:
    """Check whether a keyword/phrase or its stemmed single-word form appears."""
    t = term.lower().strip()
    if not t:
        return False
    if " " in t or any(ch in t for ch in ("(", ")", "*", "=", "@", "/")):
        return t in norm_answer
    if re.search(rf"\b{re.escape(t)}\b", norm_answer):
        return True
    stem = _simple_stem(t)
    return len(stem) >= 4 and stem in answer_stems


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return round(max(low, min(high, value)), 1)


def evaluate_answer(question: dict[str, Any], raw_answer: str) -> dict[str, Any]:
    """
    Evaluate a student's answer deterministically across Relevance, Coverage,
    Structure, and Clarity, returning scores and specific feedback.
    """
    answer = (raw_answer or "").strip()
    norm_answer = _normalize_text(answer)
    words = _tokenize_words(answer)
    word_count = len(words)
    content_words = [w for w in words if w not in STOP_WORDS and len(w) > 1]
    answer_stems = {_simple_stem(w) for w in words}
    sentences = _split_sentences(answer)
    sentence_count = len(sentences)

    if word_count < 3:
        return {
            "relevance": 0.0,
            "coverage": 0.0,
            "structure": 0.0,
            "clarity": 0.0,
            "overall_score": 0.0,
            "covered_concepts": [],
            "missing_concepts": [c["label"] for c in question.get("concepts", [])],
            "positive_points": [
                "You responded to the question." if word_count > 0 else "Question recorded."
            ],
            "improvements": [
                "Your answer was too short to evaluate.",
                "Give 3 to 4 clear sentences next time.",
            ],
            "suggestion": "Start with a simple definition, then share one example.",
            "summary": "Answer too short. Give a complete explanation in 3 to 4 sentences.",
            "word_count": word_count,
        }

    # Check if student essentially repeated the question verbatim without adding substance
    q_words = [w for w in _tokenize_words(question["text"]) if w not in STOP_WORDS]
    q_set = set(q_words)
    unique_content = set(content_words)
    non_question_content = unique_content - q_set

    # Collect known domain terms & technical acronyms for this question
    concepts = question.get("concepts", [])
    question_term_tokens: set[str] = set()
    has_concept_substance = False
    for concept in concepts:
        for term in concept.get("terms", []):
            term_tokens = [t for t in _tokenize_words(term) if t not in STOP_WORDS]
            question_term_tokens.update(term_tokens)
            if (
                not has_concept_substance
                and term_tokens
                and not set(term_tokens).issubset(q_set)
                and _term_in_answer(term, norm_answer, answer_stems)
            ):
                has_concept_substance = True

    for kw in question.get("topic_keywords", []):
        question_term_tokens.update(_tokenize_words(kw))

    # Detect explicit non-answers ("I don't know", "no idea", etc.) only when no real concept was provided
    is_non_answer = (
        any(phrase in norm_answer for phrase in NON_ANSWER_PHRASES)
        and len(non_question_content) < 8
        and not has_concept_substance
    )
    if is_non_answer:
        return {
            "relevance": 0.0,
            "coverage": 0.0,
            "structure": 0.0,
            "clarity": 0.0,
            "overall_score": 0.0,
            "covered_concepts": [],
            "missing_concepts": [c["label"] for c in question.get("concepts", [])],
            "positive_points": ["You acknowledged the question clearly."],
            "improvements": [
                "No technical explanation was provided.",
                "Share what you know about the main concept and give one example.",
            ],
            "suggestion": "Review the core topic and practice explaining it in 3 to 4 simple sentences.",
            "summary": "No technical answer was given for this question.",
            "word_count": word_count,
        }

    # Detect gibberish / non-pronounceable noise or excessive word spamming while allowing valid tech acronyms
    common_tech_acronyms = {
        "jdk", "jre", "jvm", "sql", "css", "html", "http", "https", "xml", "json", "csv",
        "jwt", "xss", "csrf", "vpc", "tls", "ssl", "dns", "tcp", "udp", "npm", "pip",
        "cli", "sdk", "api", "ide", "orm", "dom", "mvc", "tdd", "bdd", "ci", "cd",
        "ml", "ai", "nlp", "llm", "cpu", "gpu", "ram", "ssd", "git", "aws", "gcp",
    }
    known_acronyms = question_term_tokens | common_tech_acronyms
    lexical_diversity = len(set(words)) / max(word_count, 1)
    pronounceable_ratio = sum(
        1 for w in words if re.search(r"[aeiouy0-9]", w) or w in known_acronyms
    ) / max(word_count, 1)
    if (word_count >= 5 and lexical_diversity < 0.35) or pronounceable_ratio < 0.45:
        return {
            "relevance": 0.0,
            "coverage": 0.0,
            "structure": 0.0,
            "clarity": _clamp(lexical_diversity * 20.0),
            "overall_score": _clamp(WEIGHTS["clarity"] * (lexical_diversity * 20.0)),
            "covered_concepts": [],
            "missing_concepts": [c["label"] for c in question.get("concepts", [])],
            "positive_points": ["Your response was recorded."],
            "improvements": [
                "Speak clearly in meaningful technical sentences.",
                "Avoid repeating words and explain the core concept.",
            ],
            "suggestion": "Answer step by step using clear, simple English.",
            "summary": "Response was unclear or repetitive and could not be scored highly.",
            "word_count": word_count,
        }

    # Check factual accuracy contradictions in affirmative clauses
    inaccuracies = _detect_technical_inaccuracies(norm_answer)
    accuracy_factor = 0.40 if inaccuracies else 1.0

    # -----------------------------------------------------------------------
    # 1. Coverage (30%) - Graded depth across expected technical concepts
    # -----------------------------------------------------------------------
    covered_concepts: list[str] = []
    missing_concepts: list[str] = []
    concept_scores: list[float] = []

    for concept in concepts:
        terms = concept.get("terms", [])
        hits = sum(1 for term in terms if _term_in_answer(term, norm_answer, answer_stems))
        if hits == 0:
            concept_scores.append(0.0)
            missing_concepts.append(concept["label"])
        elif hits == 1:
            concept_scores.append(0.72)
            covered_concepts.append(concept["label"])
        else:
            concept_scores.append(1.0)
            covered_concepts.append(concept["label"])

    total_concepts = max(len(concepts), 1)
    coverage_ratio = sum(concept_scores) / total_concepts
    concept_hit_ratio = len(covered_concepts) / total_concepts

    coverage_score = coverage_ratio * 100.0
    if word_count < 8:
        coverage_score = min(coverage_score, 40.0)
    elif word_count < 14:
        coverage_score = min(coverage_score, 58.0 if len(covered_concepts) >= 2 else 45.0)
    elif word_count < 26:
        coverage_score = min(coverage_score, 72.0)
    coverage_score = _clamp(coverage_score * accuracy_factor)

    # -----------------------------------------------------------------------
    # 2. Relevance (30%) - Topic alignment & genuine technical substance
    # -----------------------------------------------------------------------
    topic_keywords = question.get("topic_keywords", [])
    matched_topics = [
        kw for kw in topic_keywords
        if _term_in_answer(kw, norm_answer, answer_stems)
    ]
    specific_topic_hits = sum(
        1 for kw in matched_topics if kw.lower() not in GENERIC_ROLE_TOPICS
    )
    topic_ratio = min(len(matched_topics) / max(min(len(topic_keywords), 4), 1), 1.0)
    effective_topic_ratio = max(topic_ratio, concept_hit_ratio * 0.85)

    q_overlap = len(unique_content & q_set) / max(len(q_set), 1)
    added_substance_ratio = min(len(non_question_content) / 14.0, 1.0)
    alignment_signal = min(1.0, 0.55 * concept_hit_ratio + 0.45 * effective_topic_ratio)

    # Substance and question-framing points require actual topic/concept alignment
    substance_points = 10.0 * added_substance_ratio * alignment_signal
    framing_points = 10.0 * min(q_overlap * 1.3, 1.0) * min(1.0, concept_hit_ratio * 1.4 + specific_topic_hits * 0.25)

    relevance_score = (
        34.0 * effective_topic_ratio
        + 46.0 * max(coverage_ratio, concept_hit_ratio * 0.85)
        + substance_points
        + framing_points
    )

    if len(covered_concepts) == 0:
        if specific_topic_hits == 0:
            relevance_score = min(relevance_score, 15.0)
        else:
            relevance_score = min(relevance_score, 32.0)
    if len(non_question_content) < 4:
        relevance_score = min(relevance_score, 18.0)

    relevance_score = _clamp(relevance_score * accuracy_factor)

    # -----------------------------------------------------------------------
    # 3. Structure (20%) - Logical organization tied to answer relevance
    # -----------------------------------------------------------------------
    connector_hits = sum(
        1 for marker in STRUCTURE_CONNECTORS
        if re.search(rf"\b{re.escape(marker)}\b", norm_answer)
    )
    example_hits = sum(
        1 for marker in EXAMPLE_MARKERS
        if marker in norm_answer
    )

    meaningful_depth = min(len(non_question_content) / 24.0, 1.0) * 35.0
    if sentence_count >= 3:
        sentence_points = 25.0
    elif sentence_count == 2:
        sentence_points = 15.0
    elif len(covered_concepts) >= 1 and connector_hits >= 1:
        sentence_points = 14.0
    else:
        sentence_points = 6.0
    connector_points = min(connector_hits * 10.0, 22.0)
    example_points = 18.0 if example_hits >= 1 else 0.0

    raw_structure = meaningful_depth + sentence_points + connector_points + example_points
    if len(covered_concepts) == 0:
        raw_structure = min(raw_structure, 45.0)

    relevance_gate = min(1.0, relevance_score / 55.0)
    structure_score = _clamp(raw_structure * (0.15 + 0.85 * relevance_gate) * accuracy_factor)

    # -----------------------------------------------------------------------
    # 4. Clarity (20%) - Clear, focused delivery without free points for off-topic prose
    # -----------------------------------------------------------------------
    phrase_filler_count = sum(norm_answer.count(p) for p in FILLER_PHRASES)
    word_filler_count = sum(1 for w in words if w in FILLER_WORDS)
    total_fillers = phrase_filler_count + word_filler_count
    filler_ratio = total_fillers / max(word_count, 1)

    avg_words_per_sentence = word_count / max(sentence_count, 1)

    if 7 <= avg_words_per_sentence <= 26:
        pacing_points = 40.0
    elif 5 <= avg_words_per_sentence <= 34:
        pacing_points = 28.0
    else:
        pacing_points = 15.0

    diversity_points = 30.0 if lexical_diversity >= 0.55 else (20.0 if lexical_diversity >= 0.40 else 8.0)
    filler_points = max(0.0, 30.0 - total_fillers * 5.0 - filler_ratio * 220.0)

    raw_clarity = pacing_points + diversity_points + filler_points
    if word_count < 10:
        raw_clarity *= word_count / 10.0
    elif word_count < 14:
        raw_clarity *= 0.85 + 0.15 * ((word_count - 10) / 4.0)

    clarity_gate = min(1.0, relevance_score / 50.0)
    clarity_score = _clamp(raw_clarity * (0.15 + 0.85 * clarity_gate) * accuracy_factor)

    # -----------------------------------------------------------------------
    # Weighted Overall Score (0 - 100 across full rubric range)
    # -----------------------------------------------------------------------
    overall_score = round(
        WEIGHTS["relevance"] * relevance_score
        + WEIGHTS["coverage"] * coverage_score
        + WEIGHTS["structure"] * structure_score
        + WEIGHTS["clarity"] * clarity_score,
        1,
    )

    # -----------------------------------------------------------------------
    # Concise, Actionable Feedback Generation (Short & Direct Simple English)
    # -----------------------------------------------------------------------
    positive_points: list[str] = []
    improvements: list[str] = []

    if covered_concepts and not inaccuracies:
        if len(covered_concepts) == 1:
            positive_points.append(f"You explained {covered_concepts[0].lower()} well.")
        else:
            positive_points.append(
                f"You covered key ideas like {covered_concepts[0].lower()} and {covered_concepts[1].lower()}."
            )
    if relevance_score >= 70:
        positive_points.append("You stayed focused on the main topic.")
    if example_hits >= 1 and relevance_score >= 45:
        positive_points.append("You gave a helpful real-world example.")
    if sentence_count >= 3 and connector_hits >= 1 and relevance_score >= 45:
        positive_points.append("Your answer was clear and well organized.")
    if filler_ratio <= 0.04 and clarity_score >= 70:
        positive_points.append("You spoke smoothly without extra filler words.")

    if not positive_points:
        positive_points.append("You answered in complete sentences.")
    positive_points = positive_points[:3]

    if inaccuracies:
        improvements.append(inaccuracies[0])
    if missing_concepts:
        if len(missing_concepts) == 1:
            improvements.append(f"Briefly explain {missing_concepts[0].lower()}.")
        else:
            improvements.append(
                f"Cover {missing_concepts[0].lower()} and {missing_concepts[1].lower()}."
            )
    elif relevance_score < 50:
        improvements.append("Focus directly on what the question asks.")

    if example_hits == 0:
        improvements.append("Add one short real-world example.")
    if word_count < 25:
        improvements.append("Explain your answer in 3 to 5 clear sentences.")
    elif connector_hits == 0:
        improvements.append("Link your points using words like because or for example.")
    if filler_ratio > 0.06:
        improvements.append("Cut down on filler words like um, like, or basically.")
    if avg_words_per_sentence > 30:
        improvements.append("Use shorter sentences so your answer is easy to follow.")

    if not improvements:
        improvements.append("Add one quick trade-off or edge case to stand out.")
    improvements = improvements[:2]

    if inaccuracies:
        suggestion = f"Double-check the core rules: {inaccuracies[0]}"
    elif missing_concepts:
        suggestion = f"Practice explaining {missing_concepts[0].lower()} in simple words."
    elif example_hits == 0:
        suggestion = "Support your explanation with one short practical example."
    elif word_count < 25 or connector_hits == 0:
        suggestion = "Organize your answer into definition, key reason, and example."
    elif filler_ratio > 0.06:
        suggestion = "Pause briefly between ideas instead of using filler words."
    else:
        suggestion = "Keep practicing timed answers to stay clear and confident."

    if overall_score >= 86:
        summary = "Excellent response with accurate concepts, clear structure, and confident delivery."
    elif overall_score >= 76:
        summary = "Good answer overall—adding missing details or an example will make it even stronger."
    elif overall_score >= 61:
        summary = "Average attempt—cover more key concepts and support them with clear examples."
    elif overall_score >= 41:
        summary = "Needs improvement—explain the core concepts more completely with clear reasoning."
    else:
        summary = "Poor response—review the main topic and answer directly using accurate concepts."

    return {
        "relevance": relevance_score,
        "coverage": coverage_score,
        "structure": structure_score,
        "clarity": clarity_score,
        "overall_score": overall_score,
        "covered_concepts": covered_concepts,
        "missing_concepts": missing_concepts,
        "positive_points": positive_points,
        "improvements": improvements,
        "suggestion": suggestion,
        "summary": summary,
        "word_count": word_count,
    }

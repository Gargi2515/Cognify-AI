"""SQLite database initialization and data access helpers for AI Mock Interviewer."""

import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, "database")
DEFAULT_DB_PATH = os.path.join(DATABASE_DIR, "interviewer.db")


def get_db_path() -> str:
    """Return the active SQLite database path."""
    return os.environ.get("MOCK_INTERVIEWER_DB", DEFAULT_DB_PATH)


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection with row factory and foreign keys enabled."""
    db_path = get_db_path()
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def utc_now_iso() -> str:
    """Return the current local/UTC timestamp formatted cleanly for display and sorting."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def init_db() -> None:
    """Create database tables and indexes if they do not exist."""
    conn = get_connection()
    try:
        with conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password_hash TEXT NOT NULL,
                    career_status TEXT,
                    profession TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS interview_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    job_role TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    num_questions INTEGER NOT NULL,
                    question_ids_json TEXT NOT NULL,
                    questions_data_json TEXT,
                    current_index INTEGER NOT NULL DEFAULT 0,
                    status TEXT NOT NULL DEFAULT 'in_progress',
                    practice_mode TEXT NOT NULL DEFAULT 'Voice',
                    guidelines_accepted INTEGER NOT NULL DEFAULT 0,
                    total_score REAL NOT NULL DEFAULT 0,
                    avg_relevance REAL NOT NULL DEFAULT 0,
                    avg_coverage REAL NOT NULL DEFAULT 0,
                    avg_structure REAL NOT NULL DEFAULT 0,
                    avg_clarity REAL NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    completed_at TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS interview_answers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    question_id TEXT NOT NULL,
                    question_order INTEGER NOT NULL,
                    question_text TEXT NOT NULL,
                    answer_transcript TEXT NOT NULL,
                    answer_mode TEXT NOT NULL DEFAULT 'text',
                    relevance_score REAL NOT NULL,
                    coverage_score REAL NOT NULL,
                    structure_score REAL NOT NULL,
                    clarity_score REAL NOT NULL,
                    overall_score REAL NOT NULL,
                    positive_points_json TEXT NOT NULL,
                    improvements_json TEXT NOT NULL,
                    suggestion TEXT NOT NULL,
                    sample_answer TEXT NOT NULL DEFAULT '',
                    feedback_summary TEXT NOT NULL,
                    answered_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES interview_sessions (id) ON DELETE CASCADE,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                    UNIQUE (session_id, question_id)
                );

                CREATE INDEX IF NOT EXISTS idx_sessions_user_id
                    ON interview_sessions (user_id, created_at DESC);

                CREATE INDEX IF NOT EXISTS idx_answers_session_id
                    ON interview_answers (session_id, question_order ASC);
                """
            )
            # Lightweight migration for existing databases missing career_status or profession
            user_cols = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(users)").fetchall()
            }
            if "career_status" not in user_cols:
                conn.execute("ALTER TABLE users ADD COLUMN career_status TEXT")
            if "profession" not in user_cols:
                conn.execute("ALTER TABLE users ADD COLUMN profession TEXT")

            session_cols = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(interview_sessions)").fetchall()
            }
            if "practice_mode" not in session_cols:
                conn.execute(
                    "ALTER TABLE interview_sessions ADD COLUMN practice_mode TEXT NOT NULL DEFAULT 'Voice'"
                )
            if "guidelines_accepted" not in session_cols:
                conn.execute(
                    "ALTER TABLE interview_sessions ADD COLUMN guidelines_accepted INTEGER NOT NULL DEFAULT 1"
                )
            if "questions_data_json" not in session_cols:
                conn.execute(
                    "ALTER TABLE interview_sessions ADD COLUMN questions_data_json TEXT"
                )

            answer_cols = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(interview_answers)").fetchall()
            }
            if "answer_mode" not in answer_cols:
                conn.execute(
                    "ALTER TABLE interview_answers ADD COLUMN answer_mode TEXT NOT NULL DEFAULT 'text'"
                )
            if "sample_answer" not in answer_cols:
                conn.execute(
                    "ALTER TABLE interview_answers ADD COLUMN sample_answer TEXT NOT NULL DEFAULT ''"
                )
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# User queries
# ---------------------------------------------------------------------------

def create_user(full_name: str, email: str, password_hash: str) -> int:
    """Insert a new user and return the generated user ID."""
    conn = get_connection()
    try:
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO users (full_name, email, password_hash, career_status, profession, created_at)
                VALUES (?, ?, ?, NULL, NULL, ?)
                """,
                (full_name.strip(), email.strip().lower(), password_hash, utc_now_iso()),
            )
            return int(cursor.lastrowid)
    finally:
        conn.close()


def get_user_by_email(email: str) -> Optional[dict[str, Any]]:
    """Fetch a user record by normalized email."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, full_name, email, password_hash, career_status, profession, created_at FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_user_by_id(user_id: int) -> Optional[dict[str, Any]]:
    """Fetch safe user profile fields by user ID."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, full_name, email, career_status, profession, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_user_career_status(user_id: int, career_status: str) -> None:
    """Save or update the user's career status."""
    conn = get_connection()
    try:
        with conn:
            conn.execute(
                "UPDATE users SET career_status = ? WHERE id = ?",
                (career_status.strip(), user_id),
            )
    finally:
        conn.close()


def update_user_profession(user_id: int, profession: str) -> None:
    """Save or update the user's default interview profession/job role."""
    conn = get_connection()
    try:
        with conn:
            conn.execute(
                "UPDATE users SET profession = ? WHERE id = ?",
                (profession.strip(), user_id),
            )
    finally:
        conn.close()


def update_user_profile(
    user_id: int,
    full_name: str,
    career_status: str,
    profession: Optional[str] = None,
) -> None:
    """Update the user's display name, career status, and default interview role."""
    conn = get_connection()
    try:
        with conn:
            conn.execute(
                "UPDATE users SET full_name = ?, career_status = ?, profession = ? WHERE id = ?",
                (
                    full_name.strip(),
                    career_status.strip(),
                    profession.strip() if profession else None,
                    user_id,
                ),
            )
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Interview session queries (always scoped by user_id)
# ---------------------------------------------------------------------------

def _hydrate_session(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    data["question_ids"] = json.loads(data["question_ids_json"])
    raw_qdata = data.get("questions_data_json")
    data["questions_data"] = json.loads(raw_qdata) if raw_qdata else None
    return data


def create_interview_session(
    user_id: int,
    job_role: str,
    difficulty: str,
    question_ids: list[str],
    questions_data: Optional[list[dict[str, Any]]] = None,
) -> int:
    """Create a new interview session for the logged-in user."""
    conn = get_connection()
    try:
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO interview_sessions (
                    user_id, job_role, difficulty, num_questions,
                    question_ids_json, questions_data_json, current_index,
                    status, guidelines_accepted, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, 0, 'in_progress', 0, ?)
                """,
                (
                    user_id,
                    job_role,
                    difficulty,
                    len(question_ids),
                    json.dumps(question_ids),
                    json.dumps(questions_data) if questions_data is not None else None,
                    utc_now_iso(),
                ),
            )
            return int(cursor.lastrowid)
    finally:
        conn.close()


def update_session_slot_question(
    session_id: int,
    user_id: int,
    slot_index: int,
    question_dict: dict[str, Any],
) -> bool:
    """Replace an upcoming question slot with a dynamically generated follow-up question."""
    conn = get_connection()
    try:
        with conn:
            row = conn.execute(
                "SELECT question_ids_json, questions_data_json FROM interview_sessions WHERE id = ? AND user_id = ?",
                (session_id, user_id),
            ).fetchone()
            if not row:
                return False
            question_ids = json.loads(row["question_ids_json"])
            questions_data = json.loads(row["questions_data_json"]) if row["questions_data_json"] else None
            if slot_index < 0 or slot_index >= len(question_ids):
                return False
            question_ids[slot_index] = question_dict["id"]
            if isinstance(questions_data, list) and len(questions_data) == len(question_ids):
                questions_data[slot_index] = question_dict
            conn.execute(
                """
                UPDATE interview_sessions
                SET question_ids_json = ?, questions_data_json = ?
                WHERE id = ? AND user_id = ?
                """,
                (
                    json.dumps(question_ids),
                    json.dumps(questions_data) if questions_data is not None else None,
                    session_id,
                    user_id,
                ),
            )
            return True
    finally:
        conn.close()


def mark_guidelines_accepted(session_id: int, user_id: int) -> bool:
    """Record that the user confirmed the pre-interview guidelines for this session."""
    conn = get_connection()
    try:
        with conn:
            cursor = conn.execute(
                """
                UPDATE interview_sessions
                SET guidelines_accepted = 1
                WHERE id = ? AND user_id = ?
                """,
                (session_id, user_id),
            )
            return cursor.rowcount > 0
    finally:
        conn.close()


def get_session_for_user(session_id: int, user_id: int) -> Optional[dict[str, Any]]:
    """Retrieve a session only if it belongs to the specified user."""
    conn = get_connection()
    try:
        row = conn.execute(
            """
            SELECT *
            FROM interview_sessions
            WHERE id = ? AND user_id = ?
            """,
            (session_id, user_id),
        ).fetchone()
        if not row:
            return None
        return _hydrate_session(row)
    finally:
        conn.close()


def get_latest_session_for_user(user_id: int, completed_only: bool = False) -> Optional[dict[str, Any]]:
    """Retrieve the user's most recent interview session."""
    conn = get_connection()
    try:
        query = """
            SELECT *
            FROM interview_sessions
            WHERE user_id = ?
        """
        if completed_only:
            query += " AND status = 'completed'"
        query += " ORDER BY id DESC LIMIT 1"
        row = conn.execute(query, (user_id,)).fetchone()
        if not row:
            return None
        return _hydrate_session(row)
    finally:
        conn.close()


def save_interview_answer(
    session_id: int,
    user_id: int,
    question_id: str,
    question_order: int,
    question_text: str,
    answer_transcript: str,
    evaluation: dict[str, Any],
    answer_mode: str = "text",
) -> dict[str, Any]:
    """Save an evaluated answer and advance or finalize the user's session."""
    normalized_mode = "voice" if (answer_mode or "").strip().lower() == "voice" else "text"
    conn = get_connection()
    try:
        with conn:
            session_row = conn.execute(
                "SELECT * FROM interview_sessions WHERE id = ? AND user_id = ?",
                (session_id, user_id),
            ).fetchone()
            if not session_row:
                raise PermissionError("Interview session not found for current user.")

            question_ids = json.loads(session_row["question_ids_json"])
            total_questions = len(question_ids)

            conn.execute(
                """
                INSERT INTO interview_answers (
                    session_id, user_id, question_id, question_order, question_text,
                    answer_transcript, answer_mode, relevance_score, coverage_score, structure_score,
                    clarity_score, overall_score, positive_points_json, improvements_json,
                    suggestion, sample_answer, feedback_summary, answered_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(session_id, question_id) DO UPDATE SET
                    answer_transcript = excluded.answer_transcript,
                    answer_mode = excluded.answer_mode,
                    relevance_score = excluded.relevance_score,
                    coverage_score = excluded.coverage_score,
                    structure_score = excluded.structure_score,
                    clarity_score = excluded.clarity_score,
                    overall_score = excluded.overall_score,
                    positive_points_json = excluded.positive_points_json,
                    improvements_json = excluded.improvements_json,
                    suggestion = excluded.suggestion,
                    sample_answer = excluded.sample_answer,
                    feedback_summary = excluded.feedback_summary,
                    answered_at = excluded.answered_at
                """,
                (
                    session_id,
                    user_id,
                    question_id,
                    question_order,
                    question_text,
                    answer_transcript,
                    normalized_mode,
                    evaluation["relevance"],
                    evaluation["coverage"],
                    evaluation["structure"],
                    evaluation["clarity"],
                    evaluation["overall_score"],
                    json.dumps(evaluation["positive_points"]),
                    json.dumps(evaluation["improvements"]),
                    evaluation["suggestion"],
                    evaluation.get("sample_answer", ""),
                    evaluation["summary"],
                    utc_now_iso(),
                ),
            )

            agg = conn.execute(
                """
                SELECT
                    COUNT(*) AS answered_count,
                    COALESCE(AVG(overall_score), 0) AS avg_overall,
                    COALESCE(AVG(relevance_score), 0) AS avg_rel,
                    COALESCE(AVG(coverage_score), 0) AS avg_cov,
                    COALESCE(AVG(structure_score), 0) AS avg_str,
                    COALESCE(AVG(clarity_score), 0) AS avg_cla
                FROM interview_answers
                WHERE session_id = ? AND user_id = ?
                """,
                (session_id, user_id),
            ).fetchone()

            mode_rows = conn.execute(
                """
                SELECT DISTINCT answer_mode
                FROM interview_answers
                WHERE session_id = ? AND user_id = ?
                """,
                (session_id, user_id),
            ).fetchall()
            modes = {r["answer_mode"] for r in mode_rows}
            if modes == {"voice"}:
                practice_mode = "Voice"
            elif modes == {"text"}:
                practice_mode = "Text"
            else:
                practice_mode = "Mixed"

            answered_count = int(agg["answered_count"])
            next_index = min(answered_count, total_questions)
            is_completed = answered_count >= total_questions
            status = "completed" if is_completed else "in_progress"
            completed_at = utc_now_iso() if is_completed else None

            conn.execute(
                """
                UPDATE interview_sessions
                SET current_index = ?,
                    status = ?,
                    practice_mode = ?,
                    total_score = ?,
                    avg_relevance = ?,
                    avg_coverage = ?,
                    avg_structure = ?,
                    avg_clarity = ?,
                    completed_at = COALESCE(?, completed_at)
                WHERE id = ? AND user_id = ?
                """,
                (
                    next_index,
                    status,
                    practice_mode,
                    round(float(agg["avg_overall"]), 1),
                    round(float(agg["avg_rel"]), 1),
                    round(float(agg["avg_cov"]), 1),
                    round(float(agg["avg_str"]), 1),
                    round(float(agg["avg_cla"]), 1),
                    completed_at,
                    session_id,
                    user_id,
                ),
            )

            return {
                "answered_count": answered_count,
                "total_questions": total_questions,
                "is_completed": is_completed,
                "next_index": next_index,
                "practice_mode": practice_mode,
                "session_score": round(float(agg["avg_overall"]), 1),
            }
    finally:
        conn.close()


def get_answers_for_session(session_id: int, user_id: int) -> list[dict[str, Any]]:
    """Return all saved answers for a user's interview session."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT *
            FROM interview_answers
            WHERE session_id = ? AND user_id = ?
            ORDER BY question_order ASC
            """,
            (session_id, user_id),
        ).fetchall()
        results: list[dict[str, Any]] = []
        for row in rows:
            item = dict(row)
            item["positive_points"] = json.loads(item["positive_points_json"])
            item["improvements"] = json.loads(item["improvements_json"])
            results.append(item)
        return results
    finally:
        conn.close()


def get_user_sessions(user_id: int, limit: Optional[int] = None) -> list[dict[str, Any]]:
    """List interview sessions belonging exclusively to the given user."""
    conn = get_connection()
    try:
        query = """
            SELECT
                s.*,
                (
                    SELECT COUNT(*)
                    FROM interview_answers a
                    WHERE a.session_id = s.id AND a.user_id = s.user_id
                ) AS answered_count
            FROM interview_sessions s
            WHERE s.user_id = ?
            ORDER BY s.id DESC
        """
        params: list[Any] = [user_id]
        if limit is not None:
            query += " LIMIT ?"
            params.append(limit)
        rows = conn.execute(query, params).fetchall()
        sessions: list[dict[str, Any]] = []
        for row in rows:
            item = dict(row)
            item["question_ids"] = json.loads(item["question_ids_json"])
            sessions.append(item)
        return sessions
    finally:
        conn.close()


def delete_interview_session(session_id: int, user_id: int) -> bool:
    """Permanently delete a user's single interview session and its saved answers."""
    conn = get_connection()
    try:
        with conn:
            conn.execute(
                "DELETE FROM interview_answers WHERE session_id = ? AND user_id = ?",
                (session_id, user_id),
            )
            cur = conn.execute(
                "DELETE FROM interview_sessions WHERE id = ? AND user_id = ?",
                (session_id, user_id),
            )
            return cur.rowcount > 0
    finally:
        conn.close()


def get_user_dashboard_stats(user_id: int) -> dict[str, Any]:
    """Compute summary performance metrics for the logged-in user."""
    conn = get_connection()
    try:
        row = conn.execute(
            """
            SELECT
                COUNT(CASE WHEN status = 'completed' THEN 1 END) AS completed_count,
                COUNT(*) AS total_sessions,
                COALESCE(AVG(CASE WHEN status = 'completed' THEN total_score END), 0) AS avg_score,
                COALESCE(MAX(CASE WHEN status = 'completed' THEN total_score END), 0) AS best_score
            FROM interview_sessions
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()
        return {
            "completed_count": int(row["completed_count"]),
            "total_sessions": int(row["total_sessions"]),
            "avg_score": round(float(row["avg_score"]), 1),
            "best_score": round(float(row["best_score"]), 1),
        }
    finally:
        conn.close()


def get_user_previously_asked_questions(
    user_id: int,
    job_role: Optional[str] = None,
    limit: int = 120,
) -> tuple[set[str], list[str]]:
    """
    Return previously asked question IDs and ordered recent question texts (newest first)
    for the given user from completed sessions and answered questions.
    """
    seen_ids: set[str] = set()
    recent_texts: list[str] = []
    seen_norm: set[str] = set()

    def _record_text(raw: str) -> None:
        cleaned = " ".join((raw or "").split()).strip()
        if not cleaned:
            return
        norm = cleaned.lower()
        if norm not in seen_norm:
            seen_norm.add(norm)
            recent_texts.append(cleaned)

    conn = get_connection()
    try:
        ans_query = """
            SELECT a.question_id, a.question_text
            FROM interview_answers a
            JOIN interview_sessions s ON s.id = a.session_id
            WHERE a.user_id = ?
        """
        ans_params: list[Any] = [user_id]
        if job_role:
            ans_query += " AND s.job_role = ?"
            ans_params.append(job_role)
        ans_query += " ORDER BY a.answered_at DESC, a.id DESC LIMIT ?"
        ans_params.append(limit)

        for row in conn.execute(ans_query, ans_params).fetchall():
            if row["question_id"]:
                seen_ids.add(row["question_id"])
            if row["question_text"]:
                _record_text(row["question_text"])

        sess_query = """
            SELECT question_ids_json, questions_data_json
            FROM interview_sessions
            WHERE user_id = ? AND status = 'completed'
        """
        sess_params: list[Any] = [user_id]
        if job_role:
            sess_query += " AND job_role = ?"
            sess_params.append(job_role)
        sess_query += " ORDER BY completed_at DESC, id DESC LIMIT 20"

        for row in conn.execute(sess_query, sess_params).fetchall():
            qids = json.loads(row["question_ids_json"] or "[]")
            for qid in qids:
                if qid:
                    seen_ids.add(str(qid))
            if row["questions_data_json"]:
                for qitem in json.loads(row["questions_data_json"]):
                    if isinstance(qitem, dict) and qitem.get("text"):
                        _record_text(qitem["text"])
            if len(recent_texts) >= limit:
                break

        return seen_ids, recent_texts[:limit]
    finally:
        conn.close()


def get_completed_interview_history_for_review(user_id: int) -> dict[str, Any]:
    """
    Retrieve ALL completed interview sessions and all saved answers for the given user
    in chronological order (oldest to newest), with no recent-record limit and deduplicated by ID.
    """
    conn = get_connection()
    try:
        session_rows = conn.execute(
            """
            SELECT *
            FROM interview_sessions
            WHERE user_id = ? AND status = 'completed'
            ORDER BY COALESCE(completed_at, created_at) ASC, id ASC
            """,
            (user_id,),
        ).fetchall()

        sessions: list[dict[str, Any]] = []
        seen_session_ids: set[int] = set()
        for row in session_rows:
            sid = int(row["id"])
            if sid in seen_session_ids:
                continue
            seen_session_ids.add(sid)
            sessions.append(_hydrate_session(row))

        answer_rows = conn.execute(
            """
            SELECT
                a.*,
                s.job_role AS session_job_role,
                s.difficulty AS session_difficulty,
                s.completed_at AS session_completed_at,
                s.created_at AS session_created_at
            FROM interview_answers a
            JOIN interview_sessions s
                ON s.id = a.session_id AND s.user_id = a.user_id
            WHERE a.user_id = ? AND s.status = 'completed'
            ORDER BY COALESCE(s.completed_at, s.created_at) ASC, s.id ASC, a.question_order ASC, a.id ASC
            """,
            (user_id,),
        ).fetchall()

        answers: list[dict[str, Any]] = []
        seen_answer_ids: set[int] = set()
        for row in answer_rows:
            aid = int(row["id"])
            if aid in seen_answer_ids:
                continue
            seen_answer_ids.add(aid)
            item = dict(row)
            try:
                item["positive_points"] = json.loads(item.get("positive_points_json") or "[]")
            except (TypeError, ValueError):
                item["positive_points"] = []
            try:
                item["improvements"] = json.loads(item.get("improvements_json") or "[]")
            except (TypeError, ValueError):
                item["improvements"] = []
            answers.append(item)

        return {
            "sessions": sessions,
            "answers": answers,
        }
    finally:
        conn.close()

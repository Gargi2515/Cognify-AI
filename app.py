"""AI Interview Platform - Flask Backend Application."""

import hmac
import math
import os
import re
import secrets
import sqlite3
from collections import Counter
from datetime import timedelta
from functools import wraps
from typing import Any

from dotenv import load_dotenv
from flask import (
    Flask,
    Response,
    abort,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

import database
from evaluator import WEIGHTS, evaluate_answer
from llm_service import (
    LLMUnavailableError,
    evaluate_answer_with_llm,
    generate_followup_question,
    generate_interview_questions,
    is_llm_configured,
)
from questions import (
    CAREER_STATUS_NAMES,
    CAREER_STATUSES,
    DIFFICULTY_LEVELS,
    JOB_ROLES,
    PROFESSIONS,
    QUESTION_COUNTS,
    are_questions_similar,
    get_question_by_id,
    is_followup_duplicate,
    select_questions_for_interview,
)
from voice_tts import (
    INDIAN_TTS_LOCALE,
    INDIAN_TTS_PROVIDER,
    INDIAN_TTS_VOICE_ID,
    TTSError,
    synthesize_indian_speech,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))
SECRET_FILE = os.path.join(BASE_DIR, "database", ".secret_key")
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def _load_or_create_secret_key() -> str:
    env_key = os.environ.get("MOCK_INTERVIEWER_SECRET_KEY")
    if env_key:
        return env_key
    os.makedirs(os.path.dirname(SECRET_FILE), exist_ok=True)
    if os.path.exists(SECRET_FILE):
        with open(SECRET_FILE, "r", encoding="utf-8") as fh:
            key = fh.read().strip()
            if key:
                return key
    key = secrets.token_hex(32)
    with open(SECRET_FILE, "w", encoding="utf-8") as fh:
        fh.write(key)
    return key


def create_app() -> Flask:
    """Application factory for AI Interview Platform."""
    app = Flask(__name__)
    app.config["SECRET_KEY"] = _load_or_create_secret_key()
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(hours=6)

    database.init_db()

    # -----------------------------------------------------------------------
    # Request Lifecycle, Auth, and CSRF Protection
    # -----------------------------------------------------------------------

    def _wants_json() -> bool:
        return (
            request.args.get("format") == "json"
            or request.is_json
            or request.headers.get("X-Requested-With") == "XMLHttpRequest"
            or (
                request.accept_mimetypes["application/json"]
                > request.accept_mimetypes["text/html"]
            )
        )

    def _get_csrf_token() -> str:
        if "_csrf_token" not in session:
            session["_csrf_token"] = secrets.token_urlsafe(32)
        return session["_csrf_token"]

    @app.context_processor
    def inject_template_globals() -> dict[str, Any]:
        return {
            "csrf_token": _get_csrf_token(),
            "current_user": getattr(g, "user", None),
            "career_statuses": CAREER_STATUSES,
            "career_status_names": CAREER_STATUS_NAMES,
            "job_roles": JOB_ROLES,
            "professions": PROFESSIONS,
            "difficulty_levels": DIFFICULTY_LEVELS,
            "question_counts": QUESTION_COUNTS,
        }

    @app.before_request
    def load_logged_in_user_and_verify_csrf() -> Any:
        user_id = session.get("user_id")
        g.user = database.get_user_by_id(user_id) if user_id else None
        if user_id and g.user is None:
            session.clear()

        if request.method == "POST":
            expected = session.get("_csrf_token")
            provided = (
                request.form.get("csrf_token")
                or request.headers.get("X-CSRF-Token")
            )
            if not provided and request.is_json:
                payload = request.get_json(silent=True) or {}
                provided = payload.get("csrf_token")

            if not expected or not provided or not hmac.compare_digest(str(expected), str(provided)):
                if _wants_json():
                    return jsonify({"error": "Invalid or missing security token (CSRF). Please refresh and try again."}), 403
                flash("Your form session expired. Please submit again.", "error")
                return redirect(request.referrer or url_for("index"))
        return None

    def login_required(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                if _wants_json():
                    return jsonify({"error": "Authentication required. Please log in."}), 401
                flash("Please log in to access this page.", "error")
                return redirect(url_for("login"))
            return view(*args, **kwargs)
        return wrapped

    # -----------------------------------------------------------------------
    # Public & Common Authentication Routes
    # -----------------------------------------------------------------------

    @app.route("/", methods=["GET"])
    def index():
        return render_template("index.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if g.user is not None:
            if not g.user.get("career_status") or g.user.get("career_status") not in CAREER_STATUS_NAMES:
                return redirect(url_for("select_career_status"))
            return redirect(url_for("dashboard"))

        form_data = {"full_name": "", "email": ""}
        if request.method == "POST":
            full_name = (request.form.get("full_name") or "").strip()
            email = (request.form.get("email") or "").strip().lower()
            password = request.form.get("password") or ""
            confirm_password = request.form.get("confirm_password") or ""

            form_data = {"full_name": full_name, "email": email}
            errors: list[str] = []

            if len(full_name) < 2 or len(full_name) > 80:
                errors.append("Full name must be between 2 and 80 characters.")
            if not email or not EMAIL_REGEX.match(email):
                errors.append("Please enter a valid email address.")
            if len(password) < 6:
                errors.append("Password must be at least 6 characters long.")
            if password != confirm_password:
                errors.append("Password and confirm password do not match.")

            if not errors:
                existing = database.get_user_by_email(email)
                if existing:
                    errors.append("An account with this email address already exists. Please log in.")

            if errors:
                for err in errors:
                    flash(err, "error")
                return render_template("register.html", form_data=form_data), 400

            try:
                password_hash = generate_password_hash(password)
                database.create_user(full_name, email, password_hash)
            except sqlite3.IntegrityError:
                flash("An account with this email address already exists.", "error")
                return render_template("register.html", form_data=form_data), 400
            except sqlite3.Error:
                flash("A database error occurred while creating your account. Please try again.", "error")
                return render_template("register.html", form_data=form_data), 500

            flash("Account created successfully! Please log in to continue.", "success")
            return redirect(url_for("login"))

        return render_template("register.html", form_data=form_data)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if g.user is not None:
            if not g.user.get("career_status") or g.user.get("career_status") not in CAREER_STATUS_NAMES:
                return redirect(url_for("select_career_status"))
            return redirect(url_for("dashboard"))

        form_email = ""
        if request.method == "POST":
            email = (request.form.get("email") or "").strip().lower()
            password = request.form.get("password") or ""
            form_email = email

            if not email or not password:
                flash("Please enter both your email address and password.", "error")
                return render_template("login.html", email=form_email), 400

            try:
                user = database.get_user_by_email(email)
            except sqlite3.Error:
                flash("Unable to verify credentials right now. Please try again.", "error")
                return render_template("login.html", email=form_email), 500

            if not user or not check_password_hash(user["password_hash"], password):
                flash("Invalid email address or password.", "error")
                return render_template("login.html", email=form_email), 401

            session.clear()
            session.permanent = True
            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            session["_csrf_token"] = secrets.token_urlsafe(32)

            if not user.get("career_status") or user.get("career_status") not in CAREER_STATUS_NAMES:
                flash(f"Welcome, {user['full_name']}! Please select your career status to continue.", "info")
                return redirect(url_for("select_career_status"))

            flash(f"Welcome back, {user['full_name']}!", "success")
            return redirect(url_for("dashboard"))

        return render_template("login.html", email=form_email)

    @app.route("/logout", methods=["GET"])
    def logout():
        session.clear()
        flash("You have been logged out securely.", "success")
        return redirect(url_for("login"))

    # -----------------------------------------------------------------------
    # Career Status Selection & Profile Settings
    # -----------------------------------------------------------------------

    @app.route("/select-career-status", methods=["GET", "POST"])
    @login_required
    def select_career_status():
        if request.method == "POST":
            career_status = (request.form.get("career_status") or "").strip()
            if career_status not in CAREER_STATUS_NAMES:
                flash("Please select your current career status to continue.", "error")
                return render_template(
                    "select_career_status.html",
                    selected_career_status=g.user.get("career_status") or "",
                ), 400

            try:
                database.update_user_career_status(g.user["id"], career_status)
            except sqlite3.Error:
                flash("Unable to save your career status right now. Please try again.", "error")
                return render_template(
                    "select_career_status.html",
                    selected_career_status=g.user.get("career_status") or "",
                ), 500

            flash(f"Career status saved as {career_status}.", "success")
            return redirect(url_for("dashboard"))

        return render_template(
            "select_career_status.html",
            selected_career_status=g.user.get("career_status") or "",
        )

    @app.route("/settings", methods=["GET", "POST"])
    @login_required
    def settings():
        if request.method == "POST":
            full_name = (request.form.get("full_name") or "").strip()
            career_status = (request.form.get("career_status") or "").strip()
            profession = (request.form.get("profession") or "").strip()

            errors: list[str] = []
            if len(full_name) < 2 or len(full_name) > 80:
                errors.append("Full name must be between 2 and 80 characters.")
            if career_status not in CAREER_STATUS_NAMES:
                errors.append("Please select a valid career status.")
            if profession and profession not in JOB_ROLES:
                errors.append("Please select a valid default interview profession.")

            if errors:
                for err in errors:
                    flash(err, "error")
                return render_template("settings.html"), 400

            try:
                database.update_user_profile(
                    g.user["id"],
                    full_name,
                    career_status,
                    profession or None,
                )
            except sqlite3.Error:
                flash("Unable to update profile settings due to a database error.", "error")
                return render_template("settings.html"), 500

            session["user_name"] = full_name
            flash("Profile and career status updated.", "success")
            return redirect(url_for("dashboard"))

        return render_template("settings.html")

    # -----------------------------------------------------------------------
    # Protected Interview & Dashboard Routes
    # -----------------------------------------------------------------------

    @app.route("/dashboard", methods=["GET"])
    @login_required
    def dashboard():
        if not g.user.get("career_status") or g.user.get("career_status") not in CAREER_STATUS_NAMES:
            return redirect(url_for("select_career_status"))

        preferred_role = g.user.get("profession")
        if preferred_role not in JOB_ROLES or preferred_role == "Other":
            preferred_role = JOB_ROLES[0]

        return render_template(
            "dashboard.html",
            career_status=g.user["career_status"],
            preferred_role=preferred_role,
        )

    @app.route("/start", methods=["POST"])
    @login_required
    def start_interview():
        user_id = g.user["id"]
        if request.is_json:
            payload = request.get_json(silent=True) or {}
            job_role = (payload.get("job_role") or g.user.get("profession") or "").strip()
            difficulty = (payload.get("difficulty") or "").strip()
            raw_count = payload.get("num_questions")
            raw_skills = payload.get("skills")
        else:
            job_role = (request.form.get("job_role") or g.user.get("profession") or "").strip()
            difficulty = (request.form.get("difficulty") or "").strip()
            raw_count = request.form.get("num_questions")
            raw_skills = request.form.get("skills")

        try:
            num_questions = int(raw_count)
        except (TypeError, ValueError):
            num_questions = 0

        if job_role not in JOB_ROLES:
            msg = "Please select a valid profession or job role."
            if _wants_json():
                return jsonify({"error": msg}), 400
            flash(msg, "error")
            return redirect(url_for("dashboard"))

        if difficulty not in DIFFICULTY_LEVELS:
            msg = "Please select a valid difficulty level."
            if _wants_json():
                return jsonify({"error": msg}), 400
            flash(msg, "error")
            return redirect(url_for("dashboard"))

        if num_questions not in QUESTION_COUNTS:
            msg = "Please select a valid number of questions (3, 5, 7, or 10)."
            if _wants_json():
                return jsonify({"error": msg}), 400
            flash(msg, "error")
            return redirect(url_for("dashboard"))

        prev_ids, prev_texts = database.get_user_previously_asked_questions(user_id, job_role=job_role)

        selected: list[dict[str, Any]] = []
        if is_llm_configured():
            try:
                llm_candidates = generate_interview_questions(
                    job_role,
                    difficulty,
                    num_questions,
                    exclude_texts=prev_texts,
                    skills=raw_skills,
                )
                for cand in llm_candidates:
                    if not any(
                        are_questions_similar(
                            cand["text"],
                            ex["text"],
                            cand.get("topic_keywords"),
                            ex.get("topic_keywords"),
                        )
                        for ex in selected
                    ):
                        selected.append(cand)
                    if len(selected) >= num_questions:
                        break
            except LLMUnavailableError:
                selected = []

        if len(selected) < num_questions:
            combined_exclude_texts = prev_texts + [q["text"] for q in selected]
            fallback_pool = select_questions_for_interview(
                job_role,
                difficulty,
                num_questions,
                exclude_ids=prev_ids,
                exclude_texts=combined_exclude_texts,
                skills=raw_skills,
            )
            for fq in fallback_pool:
                if not any(
                    are_questions_similar(
                        fq["text"],
                        ex["text"],
                        fq.get("topic_keywords"),
                        ex.get("topic_keywords"),
                    )
                    for ex in selected
                ):
                    selected.append({**fq, "source": fq.get("source", "bank")})
                if len(selected) >= num_questions:
                    break

        if not selected:
            msg = "No interview questions found for the chosen profession."
            if _wants_json():
                return jsonify({"error": msg}), 404
            flash(msg, "error")
            return redirect(url_for("dashboard"))

        question_ids = [q["id"] for q in selected]
        try:
            session_id = database.create_interview_session(
                user_id=user_id,
                job_role=job_role,
                difficulty=difficulty,
                question_ids=question_ids,
                questions_data=selected,
            )
        except sqlite3.Error:
            msg = "Could not start the interview session due to a database error."
            if _wants_json():
                return jsonify({"error": msg}), 500
            flash(msg, "error")
            return redirect(url_for("dashboard"))

        session["active_interview_id"] = session_id

        if _wants_json():
            return jsonify({
                "session_id": session_id,
                "redirect_url": url_for("get_question", session_id=session_id),
            })
        return redirect(url_for("get_question", session_id=session_id))

    def _resolve_session_question(
        interview: dict[str, Any],
        *,
        index: int | None = None,
        question_id: str | None = None,
    ) -> dict[str, Any] | None:
        q_data = interview.get("questions_data")
        if isinstance(q_data, list):
            if question_id is not None:
                for q in q_data:
                    if isinstance(q, dict) and q.get("id") == question_id:
                        return q
            if index is not None and 0 <= index < len(q_data):
                item = q_data[index]
                if isinstance(item, dict):
                    return item

        target_qid = question_id
        if target_qid is None and index is not None:
            qids = interview.get("question_ids") or []
            if 0 <= index < len(qids):
                target_qid = qids[index]
        return get_question_by_id(target_qid) if target_qid else None

    def _resolve_user_session(requested_id: Any) -> dict[str, Any] | None:
        user_id = g.user["id"]
        session_id = None
        if requested_id is not None:
            try:
                session_id = int(requested_id)
            except (TypeError, ValueError):
                return None
        elif session.get("active_interview_id"):
            session_id = int(session["active_interview_id"])

        if session_id is not None:
            return database.get_session_for_user(session_id, user_id)
        return database.get_latest_session_for_user(user_id, completed_only=False)

    @app.route("/confirm-guidelines", methods=["POST"])
    @login_required
    def confirm_guidelines():
        user_id = g.user["id"]
        data = request.get_json(silent=True) if request.is_json else request.form
        raw_session_id = data.get("session_id") or session.get("active_interview_id")

        try:
            session_id = int(raw_session_id)
        except (TypeError, ValueError):
            if _wants_json():
                return jsonify({"error": "Invalid interview session ID."}), 400
            flash("Invalid interview session.", "error")
            return redirect(url_for("dashboard"))

        interview = database.get_session_for_user(session_id, user_id)
        if not interview:
            if _wants_json():
                return jsonify({"error": "Interview session not found or unauthorized."}), 403
            abort(403)

        database.mark_guidelines_accepted(session_id, user_id)
        session["active_interview_id"] = session_id

        if _wants_json():
            return jsonify({
                "confirmed": True,
                "redirect_url": url_for("get_question", session_id=session_id),
            })
        return redirect(url_for("get_question", session_id=session_id))

    @app.route("/question", methods=["GET"])
    @login_required
    def get_question():
        req_id = request.args.get("session_id")
        interview = _resolve_user_session(req_id)

        if not interview:
            if req_id is not None:
                if _wants_json():
                    return jsonify({"error": "Interview session not found or access denied."}), 404
                abort(403)
            if _wants_json():
                return jsonify({"error": "No active interview session. Start one from the dashboard."}), 404
            flash("No active interview session found. Configure a new interview below.", "error")
            return redirect(url_for("dashboard"))

        session["active_interview_id"] = interview["id"]
        question_ids = interview["question_ids"]
        current_index = int(interview["current_index"])
        total_questions = len(question_ids)

        if interview["status"] == "completed" or current_index >= total_questions:
            if _wants_json():
                return jsonify({
                    "completed": True,
                    "session_id": interview["id"],
                    "result_url": url_for("show_result_by_id", session_id=interview["id"]),
                })
            return redirect(url_for("show_result_by_id", session_id=interview["id"]))

        if not interview.get("guidelines_accepted"):
            if _wants_json():
                return jsonify({
                    "guidelines_required": True,
                    "error": "Please read and confirm the interview guidelines before starting.",
                }), 403
            guidelines_context = {
                "session_id": interview["id"],
                "job_role": interview["job_role"],
                "difficulty": interview["difficulty"],
                "question_number": 0,
                "total_questions": total_questions,
            }
            return render_template("interview.html", interview=guidelines_context, show_guidelines=True)

        current_qid = question_ids[current_index]
        question = _resolve_session_question(interview, index=current_index, question_id=current_qid)
        if not question:
            if _wants_json():
                return jsonify({"error": "Question data could not be loaded."}), 500
            flash("Error loading question data.", "error")
            return redirect(url_for("dashboard"))

        payload = {
            "completed": False,
            "session_id": interview["id"],
            "job_role": interview["job_role"],
            "difficulty": interview["difficulty"],
            "question_number": current_index + 1,
            "total_questions": total_questions,
            "question": {
                "id": question["id"],
                "text": question["text"],
                "difficulty": question["difficulty"],
                "role": question["role"],
                "category": question.get("category", "Technical"),
                "is_followup": bool(question.get("is_followup", False)),
                "source": question.get("source", "bank"),
            },
        }

        if _wants_json():
            return jsonify(payload)

        return render_template("interview.html", interview=payload, show_guidelines=False)

    @app.route("/answer", methods=["POST"])
    @login_required
    def submit_answer():
        user_id = g.user["id"]
        data = request.get_json(silent=True) if request.is_json else request.form

        raw_session_id = data.get("session_id") or session.get("active_interview_id")
        try:
            session_id = int(raw_session_id)
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid interview session ID."}), 400

        interview = database.get_session_for_user(session_id, user_id)
        if not interview:
            return jsonify({"error": "Interview session not found or unauthorized."}), 403

        if not interview.get("guidelines_accepted"):
            return jsonify({"error": "Please read and confirm the interview guidelines before submitting answers."}), 403

        if interview["status"] == "completed":
            return jsonify({
                "error": "This interview session is already completed.",
                "is_completed": True,
                "result_url": url_for("show_result_by_id", session_id=session_id),
            }), 400

        question_ids = interview["question_ids"]
        current_index = int(interview["current_index"])
        if current_index >= len(question_ids):
            return jsonify({
                "error": "All questions in this interview have already been answered.",
                "is_completed": True,
                "result_url": url_for("show_result_by_id", session_id=session_id),
            }), 400

        expected_qid = question_ids[current_index]
        provided_qid = (data.get("question_id") or expected_qid).strip()
        if provided_qid != expected_qid:
            return jsonify({"error": "Question order mismatch. Please refresh the interview page."}), 409

        answer_text = (data.get("answer_text") or "").strip()
        if not answer_text:
            return jsonify({"error": "Your spoken answer is empty. Please use your microphone to record an answer before submitting."}), 400
        if len(answer_text) > 8000:
            answer_text = answer_text[:8000]

        question = _resolve_session_question(interview, index=current_index, question_id=expected_qid)
        if not question:
            return jsonify({"error": "Question could not be found."}), 500

        if is_llm_configured():
            try:
                evaluation = evaluate_answer_with_llm(question, answer_text)
            except LLMUnavailableError:
                evaluation = evaluate_answer(question, answer_text)
                evaluation.setdefault("sample_answer", "")
                evaluation.setdefault("evaluation_source", "rule_based")
        else:
            evaluation = evaluate_answer(question, answer_text)
            evaluation.setdefault("sample_answer", "")
            evaluation.setdefault("evaluation_source", "rule_based")

        try:
            progress = database.save_interview_answer(
                session_id=session_id,
                user_id=user_id,
                question_id=expected_qid,
                question_order=current_index + 1,
                question_text=question["text"],
                answer_transcript=answer_text,
                evaluation=evaluation,
                answer_mode="voice",
            )
        except PermissionError:
            return jsonify({"error": "Unauthorized interview session access."}), 403
        except sqlite3.Error:
            return jsonify({"error": "Database error while saving your answer. Please try again."}), 500

        # Dynamically adapt the next question into a contextual follow-up when appropriate
        next_slot = current_index + 1
        if (
            not progress["is_completed"]
            and next_slot < len(question_ids)
            and is_llm_configured()
            and not question.get("is_followup")
            and current_index % 2 == 0
            and evaluation.get("word_count", 0) >= 6
        ):
            existing_q_data = interview.get("questions_data") or []
            session_texts = [
                q.get("text", "") for q in existing_q_data if isinstance(q, dict) and q.get("text")
            ] or [question["text"]]
            _, hist_texts = database.get_user_previously_asked_questions(
                user_id, job_role=interview["job_role"], limit=30
            )
            asked_texts = list(dict.fromkeys(session_texts + hist_texts))
            followup_q = generate_followup_question(
                job_role=interview["job_role"],
                difficulty=interview["difficulty"],
                previous_question=question,
                previous_answer=answer_text,
                already_asked_texts=asked_texts,
            )
            if followup_q and not any(
                is_followup_duplicate(followup_q["text"], t) for t in asked_texts
            ):
                database.update_session_slot_question(session_id, user_id, next_slot, followup_q)

        return jsonify({
            "session_id": session_id,
            "question_id": expected_qid,
            "question_number": current_index + 1,
            "total_questions": progress["total_questions"],
            "is_completed": progress["is_completed"],
            "result_url": url_for("show_result_by_id", session_id=session_id),
            "evaluation": evaluation,
        })

    @app.route("/tts", methods=["POST"])
    @login_required
    def synthesize_tts():
        user_id = g.user["id"]
        data = request.get_json(silent=True) if request.is_json else request.form
        raw_session_id = data.get("session_id") or session.get("active_interview_id")
        question_id = (data.get("question_id") or "").strip()

        try:
            session_id = int(raw_session_id)
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid interview session ID."}), 400

        interview = database.get_session_for_user(session_id, user_id)
        if not interview:
            return jsonify({"error": "Interview session not found or unauthorized."}), 403

        if not interview.get("guidelines_accepted"):
            return jsonify({"error": "Please read and confirm the interview guidelines first."}), 403

        if question_id not in interview["question_ids"]:
            return jsonify({"error": "Question is not part of this interview session."}), 400

        question = _resolve_session_question(interview, question_id=question_id)
        if not question:
            return jsonify({"error": "Question not found."}), 404

        try:
            audio_bytes = synthesize_indian_speech(question["text"])
        except TTSError as exc:
            return jsonify({
                "error": str(exc),
                "provider": INDIAN_TTS_PROVIDER,
                "voice": INDIAN_TTS_VOICE_ID,
                "locale": INDIAN_TTS_LOCALE,
            }), 503

        return Response(
            audio_bytes,
            mimetype="audio/mpeg",
            headers={
                "X-TTS-Provider": INDIAN_TTS_PROVIDER,
                "X-TTS-Voice": INDIAN_TTS_VOICE_ID,
                "X-TTS-Locale": INDIAN_TTS_LOCALE,
                "Cache-Control": "private, max-age=86400",
            },
        )

    def _short_feedback_line(raw: str) -> str:
        text = re.split(r"\s+Tip:\s*", str(raw or "").strip(), maxsplit=1)[0].strip()
        if not text:
            return ""
        first = re.split(r"(?<=[.!?])\s+", text, maxsplit=1)[0].strip()
        if first and first[-1] not in ".!?":
            first += "."
        return first

    def _safe_score(val: Any) -> float | None:
        if val is None or isinstance(val, bool):
            return None
        try:
            num = float(val)
        except (TypeError, ValueError):
            return None
        if math.isnan(num) or math.isinf(num):
            return None
        return round(max(0.0, min(100.0, num)), 1)

    def _build_overall_interview_review(user_id: int) -> dict[str, Any]:
        """
        Analyze ALL completed interviews of the given user (no record limit)
        to compute cumulative stats, progression, strongest areas, recurring gaps,
        and a concise 3-5 sentence personalized overall performance review.
        """
        history = database.get_completed_interview_history_for_review(user_id)
        sessions = history["sessions"]
        answers = history["answers"]

        if not sessions:
            return {
                "has_completed": False,
                "total_completed": 0,
                "empty_message": (
                    "No completed interviews yet. Complete your first mock interview "
                    "to see your overall performance review."
                ),
            }

        answers_by_session: dict[int, list[dict[str, Any]]] = {}
        for ans in answers:
            answers_by_session.setdefault(int(ans["session_id"]), []).append(ans)

        rel_vals: list[float] = []
        cov_vals: list[float] = []
        str_vals: list[float] = []
        cla_vals: list[float] = []
        session_overall_scores: list[float] = []
        progression: list[dict[str, Any]] = []
        role_scores: dict[str, list[float]] = {}

        for idx, sess in enumerate(sessions, start=1):
            sid = int(sess["id"])
            sess_answers = answers_by_session.get(sid, [])

            # Resolve criterion averages safely (prefer non-null session values; fallback to answer means)
            def _resolve_session_metric(sess_key: str, ans_key: str) -> float | None:
                ans_nums = [_safe_score(a.get(ans_key)) for a in sess_answers]
                valid_ans = [x for x in ans_nums if x is not None]
                if valid_ans:
                    return round(sum(valid_ans) / len(valid_ans), 1)
                return _safe_score(sess.get(sess_key))

            s_rel = _resolve_session_metric("avg_relevance", "relevance_score")
            s_cov = _resolve_session_metric("avg_coverage", "coverage_score")
            s_str = _resolve_session_metric("avg_structure", "structure_score")
            s_cla = _resolve_session_metric("avg_clarity", "clarity_score")

            if s_rel is not None:
                rel_vals.append(s_rel)
            if s_cov is not None:
                cov_vals.append(s_cov)
            if s_str is not None:
                str_vals.append(s_str)
            if s_cla is not None:
                cla_vals.append(s_cla)

            if s_rel is not None and s_cov is not None and s_str is not None and s_cla is not None:
                s_overall = round(
                    (s_rel * WEIGHTS["relevance"])
                    + (s_cov * WEIGHTS["coverage"])
                    + (s_str * WEIGHTS["structure"])
                    + (s_cla * WEIGHTS["clarity"]),
                    1,
                )
            else:
                ans_overalls = [_safe_score(a.get("overall_score")) for a in sess_answers]
                valid_overalls = [x for x in ans_overalls if x is not None]
                if valid_overalls:
                    s_overall = round(sum(valid_overalls) / len(valid_overalls), 1)
                else:
                    s_overall = _safe_score(sess.get("total_score"))

            if s_overall is not None:
                session_overall_scores.append(s_overall)
                role_scores.setdefault(sess["job_role"], []).append(s_overall)

            raw_date = (sess.get("completed_at") or sess.get("created_at") or "").split(" ")[0]
            progression.append({
                "index": idx,
                "session_id": sid,
                "label": f"#{idx}",
                "role": sess["job_role"],
                "difficulty": sess["difficulty"],
                "date": raw_date or f"Session #{idx}",
                "score": s_overall,
                "has_score": s_overall is not None,
            })

        total_completed = len(sessions)
        overall_avg = round(sum(session_overall_scores) / len(session_overall_scores), 1) if session_overall_scores else None
        highest_score = max(session_overall_scores) if session_overall_scores else None
        lowest_score = min(session_overall_scores) if session_overall_scores else None

        avg_rel = round(sum(rel_vals) / len(rel_vals), 1) if rel_vals else None
        avg_cov = round(sum(cov_vals) / len(cov_vals), 1) if cov_vals else None
        avg_str = round(sum(str_vals) / len(str_vals), 1) if str_vals else None
        avg_cla = round(sum(cla_vals) / len(cla_vals), 1) if cla_vals else None

        criteria_stats = [
            ("Relevance", avg_rel, "staying focused on what each question asks"),
            ("Concept Coverage", avg_cov, "explaining key technical concepts completely"),
            ("Answer Structure", avg_str, "organizing ideas logically with examples"),
            ("Communication Clarity", avg_cla, "delivering clear and well-paced responses"),
        ]
        available_criteria = [c for c in criteria_stats if c[1] is not None]
        sorted_desc = sorted(available_criteria, key=lambda c: c[1], reverse=True)
        sorted_asc = sorted(available_criteria, key=lambda c: c[1])

        # Progression chart geometry (SVG plotted across ALL completed interviews with valid scores)
        scored_points = [p for p in progression if p["has_score"]]
        svg_w, svg_h = 680.0, 210.0
        pad_l, pad_r, pad_t, pad_b = 44.0, 26.0, 24.0, 36.0
        plot_w = svg_w - pad_l - pad_r
        plot_h = svg_h - pad_t - pad_b
        chart_points: list[dict[str, Any]] = []
        n_pts = len(scored_points)
        for i, pt in enumerate(scored_points):
            x = pad_l + (plot_w / 2.0 if n_pts == 1 else (i / (n_pts - 1)) * plot_w)
            y = pad_t + plot_h - ((pt["score"] / 100.0) * plot_h)
            chart_points.append({
                **pt,
                "x": round(x, 1),
                "y": round(y, 1),
            })

        polyline_points = " ".join(f"{p['x']},{p['y']}" for p in chart_points)
        area_points = ""
        if len(chart_points) >= 2:
            baseline_y = round(pad_t + plot_h, 1)
            area_points = f"{chart_points[0]['x']},{baseline_y} {polyline_points} {chart_points[-1]['x']},{baseline_y}"

        # Trend analysis across chronological scores
        trend_direction = "baseline"
        trend_delta = 0.0
        if len(scored_points) >= 2:
            split_at = max(1, len(scored_points) // 2)
            early_scores = [p["score"] for p in scored_points[:split_at]]
            recent_scores = [p["score"] for p in scored_points[split_at:]]
            early_mean = sum(early_scores) / len(early_scores)
            recent_mean = sum(recent_scores) / len(recent_scores)
            trend_delta = round(recent_mean - early_mean, 1)
            if trend_delta >= 4.0:
                trend_direction = "improving"
            elif trend_delta <= -4.0:
                trend_direction = "declining"
            else:
                trend_direction = "consistent"

        # Topic and recurring strength/weakness extraction across ALL completed answers
        session_q_lookup: dict[tuple[int, str], dict[str, Any]] = {}
        for sess in sessions:
            sid = int(sess["id"])
            for qitem in (sess.get("questions_data") or []):
                if isinstance(qitem, dict) and qitem.get("id"):
                    session_q_lookup[(sid, str(qitem["id"]))] = qitem

        topic_scores: dict[str, list[float]] = {}
        positive_counts: Counter[str] = Counter()
        improvement_counts: Counter[str] = Counter()
        suggestion_counts: Counter[str] = Counter()
        missed_concept_counts: Counter[str] = Counter()

        for ans in answers:
            sid = int(ans["session_id"])
            qid = str(ans.get("question_id") or "")
            a_score = _safe_score(ans.get("overall_score"))

            q_meta = session_q_lookup.get((sid, qid)) or get_question_by_id(qid)
            if q_meta and a_score is not None:
                kws = [str(k).strip() for k in (q_meta.get("topic_keywords") or []) if str(k).strip()]
                if kws:
                    topic_scores.setdefault(kws[0], []).append(a_score)

            for item in (ans.get("positive_points") or []):
                line = _short_feedback_line(item)
                if line:
                    positive_counts[line] += 1

            for item in (ans.get("improvements") or []):
                line = _short_feedback_line(item)
                if not line:
                    continue
                improvement_counts[line] += 1
                lower_l = line.lower()
                if lower_l.startswith(("cover ", "briefly explain ")):
                    missed_concept_counts[line.rstrip(".")] += 1

            sugg = _short_feedback_line(ans.get("suggestion") or "")
            if sugg:
                suggestion_counts[sugg] += 1

        # Strongest Areas
        strongest_areas: list[str] = []
        for label, val, desc in sorted_desc:
            if val >= 70.0 or len(strongest_areas) == 0:
                strongest_areas.append(f"{label} ({val}% average) — {desc}.")
            if len(strongest_areas) >= 2:
                break

        strong_topics = [
            (topic, round(sum(vals) / len(vals), 1))
            for topic, vals in topic_scores.items()
            if (sum(vals) / len(vals)) >= 72.0
        ]
        strong_topics.sort(key=lambda x: x[1], reverse=True)
        if strong_topics:
            top_names = ", ".join(t for t, _ in strong_topics[:3])
            strongest_areas.append(f"Strong technical grasp in topics such as {top_names}.")
        elif positive_counts:
            top_pos = positive_counts.most_common(1)[0][0]
            strongest_areas.append(top_pos)

        strong_roles = [
            (role, round(sum(vals) / len(vals), 1))
            for role, vals in role_scores.items()
            if (sum(vals) / len(vals)) >= 72.0
        ]
        if strong_roles and len(strongest_areas) < 3:
            best_role, best_role_avg = max(strong_roles, key=lambda x: x[1])
            strongest_areas.append(f"Consistent results in {best_role} ({best_role_avg}% average).")

        # Areas for Improvement
        improvement_areas: list[str] = []
        if sorted_asc:
            weak_label, weak_val, weak_desc = sorted_asc[0]
            if weak_val < 75.0:
                improvement_areas.append(f"{weak_label} ({weak_val}% average) — focus on {weak_desc}.")
            if len(sorted_asc) >= 2 and sorted_asc[1][1] < 65.0:
                w2_label, w2_val, w2_desc = sorted_asc[1]
                improvement_areas.append(f"{w2_label} ({w2_val}% average) — work on {w2_desc}.")

        if missed_concept_counts:
            top_missed = "; ".join(c for c, _ in missed_concept_counts.most_common(2))
            improvement_areas.append(f"Frequently missed concepts across sessions: {top_missed}.")
        elif improvement_counts:
            for line, _ in improvement_counts.most_common(2):
                if line not in improvement_areas:
                    improvement_areas.append(line)

        weak_topics = [
            (topic, round(sum(vals) / len(vals), 1))
            for topic, vals in topic_scores.items()
            if (sum(vals) / len(vals)) < 60.0
        ]
        weak_topics.sort(key=lambda x: x[1])
        if weak_topics and len(improvement_areas) < 3:
            practice_topics = ", ".join(t for t, _ in weak_topics[:3])
            improvement_areas.append(f"Practice core fundamentals in: {practice_topics}.")

        if not improvement_areas and suggestion_counts:
            improvement_areas.append(suggestion_counts.most_common(1)[0][0])

        # Build concise 3-5 sentence personalized summary in simple English
        summary_sentences: list[str] = []
        if overall_avg is not None:
            summary_sentences.append(
                f"Across all {total_completed} completed mock interview{'s' if total_completed != 1 else ''}, "
                f"your overall average score is {overall_avg}% (ranging from {lowest_score}% to {highest_score}%)."
            )
        else:
            summary_sentences.append(
                f"You have completed {total_completed} mock interview{'s' if total_completed != 1 else ''}, "
                "though numeric score records are missing on those sessions."
            )

        if sorted_desc:
            summary_sentences.append(
                f"Your strongest area is {sorted_desc[0][0]} at {sorted_desc[0][1]}%"
                + (f", with solid understanding in {strong_topics[0][0]}." if strong_topics else ".")
            )

        if sorted_asc:
            weak_name, weak_score, _ = sorted_asc[0]
            if len(sorted_desc) > 1 and weak_name != sorted_desc[0][0]:
                summary_sentences.append(
                    f"Your main area needing attention is {weak_name} ({weak_score}% average)"
                    + (f", particularly around: {missed_concept_counts.most_common(1)[0][0]}." if missed_concept_counts else ".")
                )
            elif weak_score < 70.0:
                summary_sentences.append(f"Focus on improving {weak_name}, currently averaging {weak_score}%.")

        if trend_direction == "improving":
            summary_sentences.append(
                f"Your scores show steady improvement, rising by +{trend_delta}% in your recent interviews compared to earlier ones."
            )
        elif trend_direction == "declining":
            summary_sentences.append(
                f"Your recent interview scores dipped by {trend_delta}% compared to earlier attempts, so reviewing core topics before your next session will help."
            )
        elif trend_direction == "consistent":
            summary_sentences.append(
                f"Your performance has remained consistent across all {total_completed} completed sessions."
            )
        else:
            summary_sentences.append(
                "Complete more mock interviews over time to track score progression across sessions."
            )

        # 2-3 short practical next-step suggestions
        practical_tips: list[str] = []
        for cand, _ in suggestion_counts.most_common(4):
            clean_tip = cand.rstrip(".")
            if clean_tip and clean_tip.lower() not in {t.lower() for t in practical_tips}:
                practical_tips.append(clean_tip)
            if len(practical_tips) >= 2:
                break
        if sorted_asc and len(practical_tips) < 3:
            weak_name = sorted_asc[0][0]
            if weak_name == "Answer Structure" and "organize answers into definition, reason, and example" not in " ".join(practical_tips).lower():
                practical_tips.append("organize each answer into a definition, key reason, and real-world example")
            elif weak_name == "Concept Coverage":
                practical_tips.append("cover all core parts of the question before finishing")
            elif weak_name == "Communication Clarity":
                practical_tips.append("speak in short sentences and pause instead of using filler words")
            elif weak_name == "Relevance":
                practical_tips.append("answer the main question directly in your opening sentence")
        if practical_tips:
            joined_tips = "; ".join(t[0].lower() + t[1:] if len(t) > 1 else t.lower() for t in practical_tips[:3])
            summary_sentences.append(f"To improve further, {joined_tips}.")

        return {
            "has_completed": True,
            "total_completed": total_completed,
            "overall_avg_score": overall_avg,
            "highest_score": highest_score,
            "lowest_score": lowest_score,
            "avg_relevance": avg_rel,
            "avg_coverage": avg_cov,
            "avg_structure": avg_str,
            "avg_clarity": avg_cla,
            "progression": progression,
            "chart_points": chart_points,
            "polyline_points": polyline_points,
            "area_points": area_points,
            "trend_direction": trend_direction,
            "trend_delta": trend_delta,
            "strongest_areas": strongest_areas[:3],
            "improvement_areas": improvement_areas[:3],
            "summary_sentences": summary_sentences[:5],
            "summary_text": " ".join(summary_sentences[:5]),
            "has_missing_scores": any(not p["has_score"] for p in progression),
        }

    @app.route("/result", methods=["GET"])
    @login_required
    def show_result():
        user_id = g.user["id"]
        req_id = request.args.get("session_id")
        if req_id is not None:
            try:
                session_id = int(req_id)
            except (TypeError, ValueError):
                abort(404)
            return redirect(url_for("show_result_by_id", session_id=session_id))

        target_id = session.get("active_interview_id")
        interview = database.get_session_for_user(int(target_id), user_id) if target_id else None
        if not interview or interview.get("status") != "completed":
            interview = database.get_latest_session_for_user(user_id, completed_only=True)

        overall_review = _build_overall_interview_review(user_id)
        if not interview:
            stats = database.get_user_dashboard_stats(user_id)
            return render_template("result.html", interview=None, stats=stats, overall_review=overall_review)

        return redirect(url_for("show_result_by_id", session_id=interview["id"]))

    @app.route("/result/<int:session_id>", methods=["GET"])
    @login_required
    def show_result_by_id(session_id: int):
        user_id = g.user["id"]
        interview = database.get_session_for_user(session_id, user_id)
        if not interview:
            abort(403)

        answers = database.get_answers_for_session(session_id, user_id)
        if not answers:
            flash("No answers have been submitted for this session yet.", "info")
            return redirect(url_for("get_question", session_id=session_id))

        stats = database.get_user_dashboard_stats(user_id)
        overall_review = _build_overall_interview_review(user_id)

        strengths_pool: list[str] = []
        weaknesses_pool: list[str] = []
        suggestions_pool: list[str] = []

        for ans in answers:
            for item in ans["positive_points"]:
                line = _short_feedback_line(item)
                if line and line not in strengths_pool:
                    strengths_pool.append(line)
            for item in ans["improvements"]:
                line = _short_feedback_line(item)
                if line and line not in weaknesses_pool:
                    weaknesses_pool.append(line)
            if ans["suggestion"]:
                line = _short_feedback_line(ans["suggestion"])
                if line and line not in suggestions_pool and line not in weaknesses_pool:
                    suggestions_pool.append(line)

        if len(strengths_pool) < 2 and float(interview["avg_clarity"]) >= 65:
            extra = "Your answers were clear and easy to understand."
            if extra not in strengths_pool:
                strengths_pool.append(extra)
        if not suggestions_pool:
            suggestions_pool.append("Practice answering in 3 to 5 clear sentences with one example.")

        rel_avg = max(0.0, min(100.0, round(float(interview["avg_relevance"]), 1)))
        cov_avg = max(0.0, min(100.0, round(float(interview["avg_coverage"]), 1)))
        str_avg = max(0.0, min(100.0, round(float(interview["avg_structure"]), 1)))
        cla_avg = max(0.0, min(100.0, round(float(interview["avg_clarity"]), 1)))
        overall_weighted_score = round(
            (rel_avg * 0.30) + (cov_avg * 0.30) + (str_avg * 0.20) + (cla_avg * 0.20),
            1,
        )
        rubric_breakdown = {
            "relevance": rel_avg,
            "coverage": cov_avg,
            "structure": str_avg,
            "clarity": cla_avg,
            "overall_weighted_score": overall_weighted_score,
        }

        avg_score = overall_weighted_score
        if avg_score >= 86:
            performance_label = "Excellent"
            performance_summary = (
                f"Excellent performance in {interview['job_role']} ({interview['difficulty']}). "
                "Your answers were accurate, complete, and well structured."
            )
        elif avg_score >= 76:
            performance_label = "Good"
            performance_summary = (
                f"Good performance in {interview['job_role']} ({interview['difficulty']}). "
                "Adding a few more details and examples will push your score even higher."
            )
        elif avg_score >= 61:
            performance_label = "Average"
            performance_summary = (
                f"Average performance in {interview['job_role']} ({interview['difficulty']}). "
                "Cover more key concepts and support them with clear examples."
            )
        elif avg_score >= 41:
            performance_label = "Needs Improvement"
            performance_summary = (
                f"Needs improvement in {interview['job_role']} ({interview['difficulty']}). "
                "Focus on explaining core technical ideas step by step."
            )
        else:
            performance_label = "Poor"
            performance_summary = (
                f"Low score in {interview['job_role']} ({interview['difficulty']}). "
                "Review the core topics and practice short, accurate answers aloud."
            )

        return render_template(
            "result.html",
            interview=interview,
            answers=answers,
            stats=stats,
            answered_count=len(answers),
            rubric_breakdown=rubric_breakdown,
            overall_weighted_score=overall_weighted_score,
            strengths=strengths_pool[:3],
            weaknesses=weaknesses_pool[:2],
            suggestions=suggestions_pool[:2],
            performance_label=performance_label,
            performance_summary=performance_summary,
            overall_review=overall_review,
        )

    @app.route("/history", methods=["GET"])
    @login_required
    def history():
        user_id = g.user["id"]
        role_filter = (request.args.get("role") or "").strip()
        all_sessions = database.get_user_sessions(user_id)
        if role_filter and role_filter in JOB_ROLES:
            filtered = [s for s in all_sessions if s["job_role"] == role_filter]
        else:
            role_filter = ""
            filtered = all_sessions
        unfinished_sessions = [s for s in filtered if s["status"] != "completed"]
        completed_sessions = [s for s in filtered if s["status"] == "completed"]
        stats = database.get_user_dashboard_stats(user_id)
        return render_template(
            "history.html",
            sessions=filtered,
            unfinished_sessions=unfinished_sessions,
            completed_sessions=completed_sessions,
            role_filter=role_filter,
            stats=stats,
        )

    @app.route("/history/delete/<int:session_id>", methods=["POST"])
    @login_required
    def delete_history_session(session_id: int):
        user_id = g.user["id"]
        role_filter = (request.form.get("role") or "").strip()

        interview = database.get_session_for_user(session_id, user_id)
        if not interview:
            if _wants_json():
                return jsonify({"error": "Interview record not found or access denied."}), 403
            abort(403)

        deleted = database.delete_interview_session(session_id, user_id)
        if not deleted:
            if _wants_json():
                return jsonify({"error": "Interview record could not be deleted."}), 404
            abort(404)

        if session.get("active_interview_id") == session_id:
            session.pop("active_interview_id", None)

        if _wants_json():
            return jsonify({"deleted": True, "session_id": session_id})

        flash("Interview deleted.", "success")
        if role_filter and role_filter in JOB_ROLES:
            return redirect(url_for("history", role=role_filter))
        return redirect(url_for("history"))

    # -----------------------------------------------------------------------
    # Error Handlers
    # -----------------------------------------------------------------------

    @app.errorhandler(400)
    def bad_request(err):
        if _wants_json():
            return jsonify({"error": "Bad request."}), 400
        return render_template("error.html", code=400, title="Bad Request", message="The request could not be processed. Please check your input and try again."), 400

    @app.errorhandler(403)
    def forbidden(err):
        if _wants_json():
            return jsonify({"error": "Access denied."}), 403
        return render_template("error.html", code=403, title="Access Denied", message="You do not have permission to view this interview record or page."), 403

    @app.errorhandler(404)
    def not_found(err):
        if _wants_json():
            return jsonify({"error": "Resource not found."}), 404
        return render_template("error.html", code=404, title="Page Not Found", message="The page you requested does not exist or may have been moved."), 404

    @app.errorhandler(500)
    def server_error(err):
        if _wants_json():
            return jsonify({"error": "Internal server error."}), 500
        return render_template("error.html", code=500, title="Server Error", message="An unexpected error occurred on our end. Please try again."), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

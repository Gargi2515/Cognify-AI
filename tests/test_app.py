"""Comprehensive end-to-end test suite for AI Interview Platform."""

import os
import re
import sqlite3
import tempfile
import unittest

# Configure isolated temporary database before importing app
_TMP_DIR = tempfile.TemporaryDirectory()
os.environ["MOCK_INTERVIEWER_DB"] = os.path.join(_TMP_DIR.name, "test_interviewer.db")

from app import create_app  # noqa: E402
from evaluator import evaluate_answer  # noqa: E402
from questions import (  # noqa: E402
    CAREER_STATUS_NAMES,
    DIFFICULTY_LEVELS,
    JOB_ROLES,
    QUESTIONS_BY_ID,
    select_questions_for_interview,
)


def _extract_csrf(html: str) -> str:
    match = re.search(r'(?:name="csrf_token"\s+value|data-csrf-token)="([^"]+)"', html)
    if not match:
        raise AssertionError("CSRF token not found in HTML response")
    return match.group(1)


class AIInterviewPlatformTests(unittest.TestCase):
    def setUp(self) -> None:
        self._orig_gemini_key = os.environ.pop("GEMINI_API_KEY", None)
        self.db_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.db_file.close()
        os.environ["MOCK_INTERVIEWER_DB"] = self.db_file.name
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client_a = self.app.test_client()
        self.client_b = self.app.test_client()

    def tearDown(self) -> None:
        if self._orig_gemini_key is not None:
            os.environ["GEMINI_API_KEY"] = self._orig_gemini_key
        else:
            os.environ.pop("GEMINI_API_KEY", None)
        try:
            os.remove(self.db_file.name)
        except OSError:
            pass

    def _register_login_and_select_career_status(
        self,
        client,
        name: str,
        email: str,
        career_status: str = "Student",
        password: str = "Secret123!",
    ):
        reg_page = client.get("/register")
        self.assertEqual(reg_page.status_code, 200)
        csrf = _extract_csrf(reg_page.get_data(as_text=True))

        reg_res = client.post(
            "/register",
            data={
                "csrf_token": csrf,
                "full_name": name,
                "email": email,
                "password": password,
                "confirm_password": password,
            },
            follow_redirects=True,
        )
        self.assertEqual(reg_res.status_code, 200)
        self.assertIn("Account created successfully", reg_res.get_data(as_text=True))

        # First login must redirect new user to Career Status Selection
        login_page = client.get("/login")
        csrf_login = _extract_csrf(login_page.get_data(as_text=True))
        login_res = client.post(
            "/login",
            data={
                "csrf_token": csrf_login,
                "email": email,
                "password": password,
            },
            follow_redirects=False,
        )
        self.assertEqual(login_res.status_code, 302)
        self.assertIn("/select-career-status", login_res.location)

        status_page = client.get("/select-career-status")
        self.assertEqual(status_page.status_code, 200)
        status_html = status_page.get_data(as_text=True)
        self.assertIn("Which best describes you?", status_html)
        self.assertIn("Help us personalize your interview preparation experience.", status_html)
        for option in CAREER_STATUS_NAMES:
            self.assertIn(option, status_html)
        # Ensure technical job roles are NOT mixed onto the Career Status page
        self.assertNotIn("Python Developer", status_html)
        self.assertNotIn("Cybersecurity Engineer", status_html)

        csrf_status = _extract_csrf(status_html)

        # Reject invalid career status (e.g., technical role submitted here)
        bad_status = client.post(
            "/select-career-status",
            data={"csrf_token": csrf_status, "career_status": "Python Developer"},
        )
        self.assertEqual(bad_status.status_code, 400)

        dash_res = client.post(
            "/select-career-status",
            data={"csrf_token": csrf_status, "career_status": career_status},
            follow_redirects=True,
        )
        self.assertEqual(dash_res.status_code, 200)
        dash_html = dash_res.get_data(as_text=True)
        self.assertIn(f"Welcome, {name}", dash_html)
        self.assertNotIn("Welcome Back,", dash_html)
        self.assertIn(f"Career Status: {career_status}", dash_html)
        return dash_res

    def test_01_homepage_redesign_and_auth_protection(self):
        home = self.client_a.get("/")
        self.assertEqual(home.status_code, 200)
        html = home.get_data(as_text=True)

        # Ensure polished COGNIFY AI landing page content, glass badge, sentence-case Sign Up / Sign In CTAs
        for expected in (
            "AI-Powered Voice Interview Coach",
            "COGNIFY AI",
            "Smart Mock Interview &amp; Performance Assessment System",
            "An intelligent platform designed to help students practice interviews, improve their communication skills and evaluate their performance through voice-based interaction.",
            "<span>Sign Up</span>",
            "<span>Sign In</span>",
            "New to COGNIFY AI? Create an account to get started.",
            "Home",
            "hero-tech-grid",
            "btn-landing-primary",
            "btn-landing-secondary",
        ):
            self.assertIn(expected, html)

        # Verify navbar and hero render the exact same shared logo icon design
        logo_paths = re.findall(r'<svg class="cognify-logo-svg"[^>]*>(.*?)</svg>', html, flags=re.DOTALL)
        self.assertEqual(len(logo_paths), 2)
        self.assertEqual(logo_paths[0].strip(), logo_paths[1].strip())
        self.assertNotIn("M10.7 6.5 6.3 16.2", html)

        # Ensure duplicate navbar Sign Up and removed elements are absent
        for removed in (
            "btn-nav-signup",
            "Already have an account? Sign in to continue.",
            "SIGN IN",
            "SIGN UP",
            "<footer",
            "&copy; 2026 COGNIFY AI",
            "Get Started",
            "Platform Capabilities",
            "How It Works",
            "About the Platform",
            "Voice Interview Engine",
            "Live Analysis",
            "Explore Features",
            "Your Next Interview Starts Here.",
            "Relevance",
        ):
            self.assertNotIn(removed, html)

        for protected in ("/dashboard", "/select-career-status", "/settings", "/question", "/result", "/history"):
            resp = self.client_a.get(protected, follow_redirects=False)
            self.assertEqual(resp.status_code, 302)
            self.assertIn("/login", resp.location)

        json_unauth = self.client_a.get("/question?format=json")
        self.assertEqual(json_unauth.status_code, 401)

        # Authenticated home page hero must not show "Signed in as ... Go to Dashboard" or user's name
        self._register_login_and_select_career_status(
            self.client_a, "Gargishree V", "gargi@example.com", career_status="Student"
        )
        authed_home = self.client_a.get("/").get_data(as_text=True)
        hero_section = authed_home.split('<section class="hero-futuristic">', 1)[1]
        for hidden in (
            "Signed in as",
            "Go to Dashboard",
            "hero-dashboard-return",
            "hero-dashboard-link",
            "Gargishree V",
        ):
            self.assertNotIn(hidden, hero_section)
        self.assertIn("<span>Sign Up</span>", hero_section)
        self.assertIn("<span>Sign In</span>", hero_section)

    def test_02_registration_validation_duplicate_email_and_password_hashing(self):
        reg_page = self.client_a.get("/register")
        csrf = _extract_csrf(reg_page.get_data(as_text=True))

        bad_pwd = self.client_a.post(
            "/register",
            data={
                "csrf_token": csrf,
                "full_name": "Candidate One",
                "email": "one@example.com",
                "password": "password123",
                "confirm_password": "different123",
            },
        )
        self.assertEqual(bad_pwd.status_code, 400)
        self.assertIn("do not match", bad_pwd.get_data(as_text=True))

        ok = self.client_a.post(
            "/register",
            data={
                "csrf_token": csrf,
                "full_name": "Candidate One",
                "email": "One@Example.com",
                "password": "StrongPassword1",
                "confirm_password": "StrongPassword1",
            },
            follow_redirects=True,
        )
        self.assertEqual(ok.status_code, 200)

        conn = sqlite3.connect(self.db_file.name)
        row = conn.execute("SELECT email, password_hash, career_status, profession FROM users").fetchone()
        conn.close()
        self.assertIsNotNone(row)
        self.assertEqual(row[0], "one@example.com")
        self.assertNotEqual(row[1], "StrongPassword1")
        self.assertTrue(row[1].startswith("scrypt:") or row[1].startswith("pbkdf2:"))
        self.assertIsNone(row[2])
        self.assertIsNone(row[3])

        reg_page_2 = self.client_b.get("/register")
        csrf_2 = _extract_csrf(reg_page_2.get_data(as_text=True))
        dup = self.client_b.post(
            "/register",
            data={
                "csrf_token": csrf_2,
                "full_name": "Another Candidate",
                "email": "one@example.com",
                "password": "AnotherPassword1",
                "confirm_password": "AnotherPassword1",
            },
        )
        self.assertEqual(dup.status_code, 400)
        self.assertIn("already exists", dup.get_data(as_text=True))

    def test_03_returning_user_skips_career_status_and_updates_via_settings(self):
        self._register_login_and_select_career_status(
            self.client_a, "Aarav Patel", "aarav@example.com", career_status="Fresher"
        )

        # Verify career_status and profession are stored separately in SQLite
        conn = sqlite3.connect(self.db_file.name)
        row = conn.execute("SELECT career_status, profession FROM users WHERE email = 'aarav@example.com'").fetchone()
        conn.close()
        self.assertEqual(row[0], "Fresher")
        self.assertIsNone(row[1])

        # Logout
        logout_res = self.client_a.get("/logout", follow_redirects=True)
        self.assertEqual(logout_res.status_code, 200)
        self.assertIn("logged out", logout_res.get_data(as_text=True))

        # Returning user logs in -> goes directly to dashboard, skipping /select-career-status
        login_page = self.client_a.get("/login")
        csrf = _extract_csrf(login_page.get_data(as_text=True))
        returning_login = self.client_a.post(
            "/login",
            data={"csrf_token": csrf, "email": "aarav@example.com", "password": "Secret123!"},
            follow_redirects=False,
        )
        self.assertEqual(returning_login.status_code, 302)
        self.assertIn("/dashboard", returning_login.location)

        # Update career status & optional default interview profession via Profile & Settings
        settings_page = self.client_a.get("/settings")
        self.assertEqual(settings_page.status_code, 200)
        csrf_settings = _extract_csrf(settings_page.get_data(as_text=True))

        updated = self.client_a.post(
            "/settings",
            data={
                "csrf_token": csrf_settings,
                "full_name": "Aarav Patel",
                "career_status": "Working Professional",
                "profession": "Cloud Engineer",
            },
            follow_redirects=True,
        )
        self.assertEqual(updated.status_code, 200)
        self.assertIn("Career Status: Working Professional", updated.get_data(as_text=True))

        conn = sqlite3.connect(self.db_file.name)
        row2 = conn.execute("SELECT career_status, profession FROM users WHERE email = 'aarav@example.com'").fetchone()
        conn.close()
        self.assertEqual(row2[0], "Working Professional")
        self.assertEqual(row2[1], "Cloud Engineer")

    def test_04_all_11_professions_question_selection(self):
        self.assertEqual(len(JOB_ROLES), 11)
        for role in JOB_ROLES:
            self.assertNotIn(role, CAREER_STATUS_NAMES)
            for diff in DIFFICULTY_LEVELS:
                selected = select_questions_for_interview(role, diff, 5)
                self.assertEqual(len(selected), 5)
                self.assertEqual(len({q["id"] for q in selected}), 5)
                for q in selected:
                    self.assertEqual(q["role"], role)

    def test_05_evaluator_rubric_and_weights(self):
        q = QUESTIONS_BY_ID["py_beg_1"]
        strong_answer = (
            "In Python, the main difference between a list and a tuple is mutability. "
            "Firstly, a list is mutable and uses square brackets, meaning you can append or modify elements after creation. "
            "In contrast, a tuple is immutable and uses parentheses, so its contents cannot change. "
            "Because tuples are immutable, they use less memory, are slightly faster to iterate, and can serve as dictionary keys. "
            "For example, I would use a list for a dynamic shopping cart, whereas a tuple works well for fixed GPS coordinates."
        )
        weak_answer = "Basically like um lists and stuff are things in python you know."

        good_eval = evaluate_answer(q, strong_answer)
        weak_eval = evaluate_answer(q, weak_answer)

        expected_good = round(
            0.30 * good_eval["relevance"]
            + 0.30 * good_eval["coverage"]
            + 0.20 * good_eval["structure"]
            + 0.20 * good_eval["clarity"],
            1,
        )
        self.assertEqual(good_eval["overall_score"], expected_good)
        self.assertGreaterEqual(good_eval["overall_score"], 80.0)
        self.assertLess(weak_eval["overall_score"], 45.0)

    def test_06_full_interview_lifecycle_and_user_isolation(self):
        dash_a = self._register_login_and_select_career_status(
            self.client_a, "Priya Nair", "priya@example.com", career_status="Student"
        )
        self._register_login_and_select_career_status(
            self.client_b, "Rohan Verma", "rohan@example.com", career_status="Job Seeker"
        )

        csrf_a = _extract_csrf(dash_a.get_data(as_text=True))

        # Career Status -> Student; Interview Setup -> Python Developer -> Beginner -> 3 Questions
        start_resp = self.client_a.post(
            "/start",
            data={
                "csrf_token": csrf_a,
                "job_role": "Python Developer",
                "difficulty": "Beginner",
                "num_questions": "3",
            },
            follow_redirects=False,
        )
        self.assertEqual(start_resp.status_code, 302)
        self.assertIn("/question", start_resp.location)

        # First visit to /question shows Guidelines screen (no question loaded yet)
        guidelines_page = self.client_a.get(start_resp.location)
        self.assertEqual(guidelines_page.status_code, 200)
        guidelines_html = guidelines_page.get_data(as_text=True)
        self.assertIn("Welcome to Your AI Mock Interview!", guidelines_html)
        self.assertNotIn("startSpeakingBtn", guidelines_html)
        csrf_guidelines = _extract_csrf(guidelines_html)

        # JSON question fetch is blocked until user confirms OK
        blocked_json = self.client_a.get("/question?format=json")
        self.assertEqual(blocked_json.status_code, 403)

        # User clicks OK -> interview session begins and Question 1 loads
        interview_page = self.client_a.post(
            "/confirm-guidelines",
            data={"csrf_token": csrf_guidelines},
            follow_redirects=True,
        )
        self.assertEqual(interview_page.status_code, 200)
        interview_html = interview_page.get_data(as_text=True)
        csrf_interview = _extract_csrf(interview_html)

        q1_json = self.client_a.get("/question?format=json").get_json()
        session_id = q1_json["session_id"]

        empty_resp = self.client_a.post(
            "/answer",
            json={"session_id": session_id, "question_id": q1_json["question"]["id"], "answer_text": "   "},
            headers={"X-CSRF-Token": csrf_interview},
        )
        self.assertEqual(empty_resp.status_code, 400)

        for idx in range(3):
            q_data = self.client_a.get(f"/question?session_id={session_id}&format=json").get_json()
            self.assertFalse(q_data["completed"])
            self.assertEqual(q_data["question_number"], idx + 1)
            self.assertEqual(q_data["question"]["role"], "Python Developer")

            ans_resp = self.client_a.post(
                "/answer",
                json={
                    "session_id": session_id,
                    "question_id": q_data["question"]["id"],
                    "answer_text": (
                        "First, let me explain this Python concept clearly. Because hash tables and mutable or immutable "
                        "objects behave differently in memory, understanding value equality versus identity or iteration "
                        "matters in practice. For example, using appropriate data structures improves performance and readability."
                    ),
                },
                headers={"X-CSRF-Token": csrf_interview},
            )
            self.assertEqual(ans_resp.status_code, 200)
            ans_json = ans_resp.get_json()
            self.assertEqual(ans_json["is_completed"], idx == 2)

        result_a = self.client_a.get(f"/result/{session_id}")
        self.assertEqual(result_a.status_code, 200)
        result_html = result_a.get_data(as_text=True)
        self.assertIn("Interview Performance Report", result_html)
        self.assertIn("Review your interview performance, understand your strengths, and identify areas where you can improve.", result_html)
        self.assertIn("Python Developer", result_html)

        # User B isolation checks
        self.assertEqual(self.client_b.get(f"/result/{session_id}").status_code, 403)
        self.assertEqual(self.client_b.get(f"/question?session_id={session_id}").status_code, 403)

        history_b_html = self.client_b.get("/history").get_data(as_text=True)
        self.assertIn("Sessions (0)", history_b_html)
        self.assertNotIn(f"/result/{session_id}", history_b_html)

    def test_07_csrf_protection_enforced(self):
        res = self.client_a.post(
            "/login",
            data={"email": "nobody@example.com", "password": "password"},
            follow_redirects=False,
        )
        self.assertEqual(res.status_code, 302)

    def test_08_voice_only_interview_interface(self):
        dash = self._register_login_and_select_career_status(
            self.client_a, "Meera Krishnan", "meera@example.com", career_status="Student"
        )
        dash_html = dash.get_data(as_text=True)
        # Dashboard role dropdown must exclude "Other" and preserve all other roles
        role_select_match = re.search(r'<select id="job_role"[^>]*>(.*?)</select>', dash_html, flags=re.DOTALL)
        self.assertIsNotNone(role_select_match)
        role_options_html = role_select_match.group(1)
        self.assertNotIn('value="Other"', role_options_html)
        for role in JOB_ROLES:
            if role != "Other":
                self.assertIn(f'value="{role}"', role_options_html)

        csrf = _extract_csrf(dash_html)

        start_resp = self.client_a.post(
            "/start",
            data={"csrf_token": csrf, "job_role": "Web Developer", "difficulty": "Beginner", "num_questions": "3"},
            follow_redirects=True,
        )
        self.assertEqual(start_resp.status_code, 200)
        guidelines_html = start_resp.get_data(as_text=True)

        # Guidelines must appear first, BEFORE any question or voice controls
        for expected_guide in (
            "Welcome to Your AI Mock Interview!",
            "Before starting your interview, please read the following instructions:",
            "Voice Interview Instructions",
            "Interview Guidelines",
            "Performance Evaluation",
            "Relevance",
            "Coverage",
            "Structure",
            "Clarity",
            "confirmGuidelinesBtn",
            ">OK<",
        ):
            self.assertIn(expected_guide, guidelines_html)

        self.assertNotIn("questionText", guidelines_html)
        self.assertNotIn("startSpeakingBtn", guidelines_html)
        self.assertEqual(self.client_a.get("/question?format=json").status_code, 403)

        # Confirm OK to start Question 1
        csrf_g = _extract_csrf(guidelines_html)
        confirmed = self.client_a.post(
            "/confirm-guidelines",
            data={"csrf_token": csrf_g},
            follow_redirects=True,
        )
        self.assertEqual(confirmed.status_code, 200)
        html = confirmed.get_data(as_text=True)

        # Ensure all text-answer UI, repeated sidebar Interview Guide, voice dropdown, Voice Support Note, and pre-start guidelines are absent
        for forbidden in (
            "tips-sidebar",
            "Welcome to Your AI Mock Interview!",
            "<textarea",
            "voiceSelect",
            "Select English Voice",
            "speechNotice",
            "info-banner",
            "This interview uses browser-based speech recognition",
            "textModeTab",
            "voiceModeTab",
            "voiceRecommendationBox",
            "tryVoiceBtn",
            "Text Answer (Type Response)",
            "Try Voice Answer for Better Feedback",
            "Want more realistic interview feedback",
        ):
            self.assertNotIn(forbidden, html)

        # Ensure voice-only controls remain present
        for expected in (
            "Voice Answer (Microphone)",
            "startSpeakingBtn",
            "stopSpeakingBtn",
            "retryAnswerBtn",
            "answerTranscriptDisplay",
            "submitAnswerBtn",
        ):
            self.assertIn(expected, html)

        csrf_iv = _extract_csrf(html)
        q1 = self.client_a.get("/question?format=json").get_json()
        sid = q1["session_id"]
        spoken_transcript = (
            "First, semantic HTML uses meaningful elements like header, nav, main, and article rather than generic divs. "
            "Because screen readers rely on landmarks, it improves accessibility, and search crawlers also understand page structure for SEO."
        )

        for idx in range(3):
            qd = self.client_a.get(f"/question?session_id={sid}&format=json").get_json()
            resp = self.client_a.post(
                "/answer",
                json={"session_id": sid, "question_id": qd["question"]["id"], "answer_text": spoken_transcript},
                headers={"X-CSRF-Token": csrf_iv},
            )
            self.assertEqual(resp.status_code, 200)
            payload = resp.get_json()
            self.assertEqual(payload["is_completed"], idx == 2)

        history_html = self.client_a.get("/history").get_data(as_text=True)
        self.assertIn("mode-voice", history_html)
        self.assertNotIn("mode-text", history_html)

        result_html = self.client_a.get(f"/result/{sid}").get_data(as_text=True)
        self.assertIn("Interview Performance Report", result_html)
        self.assertIn("Review your interview performance, understand your strengths, and identify areas where you can improve.", result_html)
        self.assertNotIn("interview-badges", result_html)
        self.assertNotIn("Voice Practice", result_html)
        self.assertNotIn("Text Practice", result_html)

        # Results page must not repeat question-by-question review or show removed buttons
        for removed_on_results in (
            "Question-by-Question Review",
            "Per-Question Scores",
            "Start Another Interview",
            "View Interview History",
        ):
            self.assertNotIn(removed_on_results, result_html)

        # Immediate post-submission review remains intact on the interview page
        self.assertIn("feedbackPanel", html)
        self.assertIn("Answer Feedback &amp; Score Breakdown", html)

    def test_09_stats_moved_from_dashboard_to_results_completed_only(self):
        dash_a = self._register_login_and_select_career_status(
            self.client_a, "Neha Verma", "neha@example.com", career_status="Fresher"
        )
        dash_html = dash_a.get_data(as_text=True)

        for removed_from_dash in (
            "stats-grid",
            "Completed Interviews",
            "Average Performance Score",
            "Best Score",
            "Total Sessions",
            "Update in Profile Settings",
            "Unfinished Interview Session",
            "Recent Results",
            "Previous Interview History",
        ):
            self.assertNotIn(removed_from_dash, dash_html)

        for kept in (
            "Personalized Workspace",
            "Welcome, Neha Verma",
            "Career Status: Fresher",
            "Start New Interview",
            ">Dashboard<",
            ">History<",
            ">Results<",
            "Profile &amp; Settings",
        ):
            self.assertIn(kept, dash_html)

        # Ensure the two extra buttons are removed from the dashboard welcome hero section
        self.assertNotIn('<a href="/history" class="btn btn-outline-light">Interview History</a>', dash_html)
        self.assertNotIn('<a href="/settings" class="btn btn-outline-light">Profile &amp; Settings</a>', dash_html)

        # Before completing any interview, /result shows empty state (no stats-grid)
        empty_result = self.client_a.get("/result")
        self.assertEqual(empty_result.status_code, 200)
        empty_html = empty_result.get_data(as_text=True)
        self.assertIn("Complete your first interview to view your performance statistics.", empty_html)
        self.assertNotIn("stats-grid", empty_html)

        # Start an interview and answer ONLY 1 of 3 questions (incomplete/abandoned)
        csrf_a = _extract_csrf(dash_html)
        self.client_a.post(
            "/start",
            data={"csrf_token": csrf_a, "job_role": "Python Developer", "difficulty": "Beginner", "num_questions": "3"},
        )
        self.client_a.post("/confirm-guidelines", data={"csrf_token": csrf_a})
        q1 = self.client_a.get("/question?format=json").get_json()
        incomplete_sid = q1["session_id"]
        self.client_a.post(
            "/answer",
            json={
                "session_id": incomplete_sid,
                "question_id": q1["question"]["id"],
                "answer_text": "Lists are mutable and tuples are immutable in Python.",
            },
            headers={"X-CSRF-Token": csrf_a},
        )

        # Incomplete session must NOT show or count as completed performance stats
        res_after_partial = self.client_a.get("/result")
        self.assertEqual(res_after_partial.status_code, 200)
        partial_html = res_after_partial.get_data(as_text=True)
        self.assertIn("Complete your first interview to view your performance statistics.", partial_html)
        self.assertNotIn("stats-grid", partial_html)

        res_partial_direct = self.client_a.get(f"/result/{incomplete_sid}")
        self.assertEqual(res_partial_direct.status_code, 200)
        self.assertNotIn("stats-grid", res_partial_direct.get_data(as_text=True))

        # Now start and COMPLETE a 3-question interview
        self.client_a.post(
            "/start",
            data={"csrf_token": csrf_a, "job_role": "Python Developer", "difficulty": "Beginner", "num_questions": "3"},
        )
        self.client_a.post("/confirm-guidelines", data={"csrf_token": csrf_a})
        completed_sid = self.client_a.get("/question?format=json").get_json()["session_id"]
        strong_text = (
            "First, lists are mutable using square brackets while tuples are immutable using parentheses. "
            "Because tuples are immutable, they use less memory and can be dictionary keys. "
            "For example, use a list for dynamic items and a tuple for fixed coordinates."
        )
        for _ in range(3):
            qd = self.client_a.get(f"/question?session_id={completed_sid}&format=json").get_json()
            self.client_a.post(
                "/answer",
                json={"session_id": completed_sid, "question_id": qd["question"]["id"], "answer_text": strong_text},
                headers={"X-CSRF-Token": csrf_a},
            )

        # Dashboard remains clean even with both unfinished and completed sessions in DB
        dash_after_html = self.client_a.get("/dashboard").get_data(as_text=True)
        self.assertNotIn("Unfinished Interview Session", dash_after_html)
        self.assertNotIn("Recent Results", dash_after_html)

        # History displays both Unfinished Interviews (Resume Interview) and Completed Interviews (View Results)
        history_html = self.client_a.get("/history").get_data(as_text=True)
        for expected_hist in (
            "Unfinished Interviews (1)",
            "Resume Interview",
            "Completed Interviews &amp; Previous Results (1)",
            "View Results",
            f"/question?session_id={incomplete_sid}",
            f"/result/{completed_sid}",
        ):
            self.assertIn(expected_hist, history_html)

        # Now /result shows the 4 statistics: 1 completed, 2 total sessions (1 incomplete excluded from avg/best)
        final_result = self.client_a.get("/result", follow_redirects=True)
        self.assertEqual(final_result.status_code, 200)
        final_html = final_result.get_data(as_text=True)
        for stat_label in (
            "stats-grid",
            "Completed Interviews",
            "Average Performance Score",
            "Best Score",
            "Total Sessions",
        ):
            self.assertIn(stat_label, final_html)

        from database import get_user_by_email, get_user_dashboard_stats
        user_a = get_user_by_email("neha@example.com")
        stats_a = get_user_dashboard_stats(user_a["id"])
        self.assertEqual(stats_a["completed_count"], 1)
        self.assertEqual(stats_a["total_sessions"], 2)
        self.assertEqual(stats_a["avg_score"], stats_a["best_score"])
        self.assertGreater(stats_a["avg_score"], 0.0)

        # User B still sees empty state on /result and keeps private zero stats
        self._register_login_and_select_career_status(
            self.client_b, "Vikram Rao", "vikram@example.com", career_status="Student"
        )
        b_result_html = self.client_b.get("/result").get_data(as_text=True)
        self.assertIn("Complete your first interview to view your performance statistics.", b_result_html)
        self.assertNotIn("stats-grid", b_result_html)

    def test_10_simplified_questions_and_voice_pacing(self):
        from questions import JOB_ROLES, QUESTION_BANK

        self.assertGreaterEqual(len(QUESTION_BANK), 180)
        roles_present = {q["role"] for q in QUESTION_BANK}
        self.assertEqual(roles_present, set(JOB_ROLES))

        for q in QUESTION_BANK:
            text = q["text"].strip()
            self.assertTrue(len(text) > 15, f"Question too short: {q['id']}")
            self.assertTrue(text.endswith("?") or text.endswith("."), f"Question punctuation issue: {q['id']}")
            self.assertNotIn("e.g.", text, f"Abbreviation should stay simple English: {q['id']}")
            self.assertTrue(len(q["concepts"]) >= 3, f"Concepts preserved: {q['id']}")
            self.assertTrue(len(q["topic_keywords"]) >= 3, f"Keywords preserved: {q['id']}")

        js_resp = self.client_a.get("/static/js/interview.js")
        self.assertEqual(js_resp.status_code, 200)
        js_code = js_resp.get_data(as_text=True)
        js_resp.close()
        self.assertIn("utterance.rate = 0.88;", js_code)
        self.assertIn("SENTENCE_PAUSE_MS", js_code)
        self.assertIn("splitIntoSentences", js_code)
        self.assertIn("formatTextForClearSpeech", js_code)
        self.assertIn("resolveFixedVoice", js_code)
        self.assertIn("fixedVoiceId", js_code)
        self.assertIn('FIXED_VOICE_LANG = "en-IN"', js_code)
        self.assertIn("INDIAN_FEMALE_VOICE_PRIORITY", js_code)
        self.assertIn("isIndianEnglishVoice", js_code)
        self.assertIn("notifyIndianVoiceUnavailable", js_code)
        self.assertIn("en-IN-NeerjaExpressiveNeural", js_code)
        self.assertIn("state.ttsUrl", js_code)
        self.assertNotIn("voiceSelect", js_code)
        self.assertNotIn("populateVoices", js_code)
        lower_js = js_code.lower()
        for non_indian in ("google us english", "google uk english", "microsoft zira", "samantha", "daniel"):
            self.assertNotIn(non_indian, lower_js)

    def test_11_indian_english_neural_tts_endpoint(self):
        from unittest.mock import patch
        import voice_tts

        self.assertEqual(voice_tts.INDIAN_TTS_PROVIDER, "edge-tts")
        self.assertEqual(voice_tts.INDIAN_TTS_LOCALE, "en-IN")
        self.assertEqual(voice_tts.INDIAN_TTS_VOICE_ID, "en-IN-NeerjaExpressiveNeural")
        self.assertEqual(voice_tts.INDIAN_TTS_RATE, "-12%")
        self.assertEqual(
            voice_tts.format_text_for_indian_speech(
                "Hello! Welcome to your COGNIFY AI mock interview. Let us begin with *args and O(n^2)."
            ),
            "Hello! Welcome to your Cognify AI mock interview. Let us begin with star args and O of n squared.",
        )

        dash = self._register_login_and_select_career_status(
            self.client_a, "Ananya Iyer", "ananya@example.com", career_status="Student"
        )
        dash_html = dash.get_data(as_text=True)
        # Dashboard role dropdown must exclude "Other" and preserve all other roles
        role_select_match = re.search(r'<select id="job_role"[^>]*>(.*?)</select>', dash_html, flags=re.DOTALL)
        self.assertIsNotNone(role_select_match)
        role_options_html = role_select_match.group(1)
        self.assertNotIn('value="Other"', role_options_html)
        for role in JOB_ROLES:
            if role != "Other":
                self.assertIn(f'value="{role}"', role_options_html)

        csrf = _extract_csrf(dash_html)

        start_resp = self.client_a.post(
            "/start",
            data={"csrf_token": csrf, "job_role": "Python Developer", "difficulty": "Beginner", "num_questions": "3"},
            follow_redirects=True,
        )
        self.assertEqual(start_resp.status_code, 200)
        guidelines_html = start_resp.get_data(as_text=True)
        csrf_g = _extract_csrf(guidelines_html)

        confirmed = self.client_a.post(
            "/confirm-guidelines",
            data={"csrf_token": csrf_g},
            follow_redirects=True,
        )
        interview_html = confirmed.get_data(as_text=True)
        self.assertIn('data-tts-url="/tts"', interview_html)
        self.assertIn('data-tts-voice="en-IN-NeerjaExpressiveNeural"', interview_html)

        q_data = self.client_a.get("/question?format=json").get_json()
        sid = q_data["session_id"]
        qid = q_data["question"]["id"]
        csrf_iv = _extract_csrf(interview_html)

        fake_mp3 = b"ID3\x03\x00\x00\x00\x00\x00\x00mock-neerja-en-in-audio"
        with patch("app.synthesize_indian_speech", return_value=fake_mp3) as mock_synth:
            tts_resp = self.client_a.post(
                "/tts",
                json={"session_id": sid, "question_id": qid},
                headers={"X-CSRF-Token": csrf_iv},
            )
            self.assertEqual(tts_resp.status_code, 200)
            self.assertEqual(tts_resp.mimetype, "audio/mpeg")
            self.assertEqual(tts_resp.headers.get("X-TTS-Provider"), "edge-tts")
            self.assertEqual(tts_resp.headers.get("X-TTS-Voice"), "en-IN-NeerjaExpressiveNeural")
            self.assertEqual(tts_resp.headers.get("X-TTS-Locale"), "en-IN")
            self.assertEqual(tts_resp.data, fake_mp3)
            mock_synth.assert_called_once_with(q_data["question"]["text"])

            # Replay request uses the same question and returns the same voice & audio
            replay_resp = self.client_a.post(
                "/tts",
                json={"session_id": sid, "question_id": qid},
                headers={"X-CSRF-Token": csrf_iv},
            )
            self.assertEqual(replay_resp.status_code, 200)
            self.assertEqual(replay_resp.headers.get("X-TTS-Voice"), "en-IN-NeerjaExpressiveNeural")
            self.assertEqual(replay_resp.data, fake_mp3)

        # Simulated TTS failure must return 503 rather than switching to a foreign accent
        with patch("app.synthesize_indian_speech", side_effect=voice_tts.TTSError("offline")):
            err_resp = self.client_a.post(
                "/tts",
                json={"session_id": sid, "question_id": qid},
                headers={"X-CSRF-Token": csrf_iv},
            )
            self.assertEqual(err_resp.status_code, 503)
            self.assertEqual(err_resp.get_json()["voice"], "en-IN-NeerjaExpressiveNeural")

        # User B cannot synthesize audio for User A's session
        self._register_login_and_select_career_status(
            self.client_b, "Rohan Kapoor", "rohan@example.com", career_status="Fresher"
        )
        b_csrf = _extract_csrf(self.client_b.get("/dashboard").get_data(as_text=True))
        unauth_resp = self.client_b.post(
            "/tts",
            json={"session_id": sid, "question_id": qid},
            headers={"X-CSRF-Token": b_csrf},
        )
        self.assertEqual(unauth_resp.status_code, 403)

    def test_12_concise_feedback_in_results_and_evaluator(self):
        q = QUESTIONS_BY_ID["py_beg_1"]
        eval_partial = evaluate_answer(
            q,
            "Lists can be changed after creation while tuples stay fixed.",
        )
        self.assertTrue(1 <= len(eval_partial["positive_points"]) <= 3)
        self.assertTrue(1 <= len(eval_partial["improvements"]) <= 2)
        self.assertNotIn("Tip:", eval_partial["suggestion"])
        self.assertLessEqual(len(eval_partial["suggestion"]), 120)
        for item in eval_partial["positive_points"] + eval_partial["improvements"] + [eval_partial["suggestion"]]:
            self.assertLessEqual(len(item), 120)
            self.assertEqual(len(re.findall(r"[.!?]", item)), 1, f"Expected single sentence: {item}")

        dash = self._register_login_and_select_career_status(
            self.client_a, "Sneha Nair", "sneha@example.com", career_status="Student"
        )
        csrf = _extract_csrf(dash.get_data(as_text=True))
        start_resp = self.client_a.post(
            "/start",
            data={"csrf_token": csrf, "job_role": "Python Developer", "difficulty": "Beginner", "num_questions": "3"},
            follow_redirects=True,
        )
        csrf_g = _extract_csrf(start_resp.get_data(as_text=True))
        interview_html = self.client_a.post(
            "/confirm-guidelines",
            data={"csrf_token": csrf_g},
            follow_redirects=True,
        ).get_data(as_text=True)
        csrf_iv = _extract_csrf(interview_html)

        sid = None
        for idx in range(3):
            qd = self.client_a.get("/question?format=json").get_json()
            sid = qd["session_id"]
            ans = (
                "First, in Python data structures, lists are mutable whereas tuples cannot change, "
                "and for example dictionaries use hash tables for fast key lookups."
            )
            res = self.client_a.post(
                "/answer",
                json={"session_id": sid, "question_id": qd["question"]["id"], "answer_text": ans},
                headers={"X-CSRF-Token": csrf_iv},
            )
            self.assertEqual(res.status_code, 200)

        result_html = self.client_a.get(f"/result/{sid}").get_data(as_text=True)
        self.assertIn("insight-good", result_html)
        self.assertIn("insight-warn", result_html)
        self.assertIn("insight-tip", result_html)

        def _extract_bullets(card_class: str) -> list[str]:
            m = re.search(rf'class="panel-card insight-card {card_class}".*?<ul>(.*?)</ul>', result_html, flags=re.DOTALL)
            self.assertIsNotNone(m)
            return [b.strip() for b in re.findall(r"<li>(.*?)</li>", m.group(1), flags=re.DOTALL)]

        strengths = _extract_bullets("insight-good")
        weaknesses = _extract_bullets("insight-warn")
        suggestions = _extract_bullets("insight-tip")

        self.assertTrue(2 <= len(strengths) <= 3, f"Unexpected strengths count: {strengths}")
        self.assertTrue(1 <= len(weaknesses) <= 2, f"Unexpected weaknesses count: {weaknesses}")
        self.assertTrue(1 <= len(suggestions) <= 2, f"Unexpected suggestions count: {suggestions}")
        for line in strengths + weaknesses + suggestions:
            self.assertLessEqual(len(line), 120)
            self.assertEqual(len(re.findall(r"[.!?]", line)), 1, f"Expected one short sentence: {line}")

    def test_13_rubric_breakdown_weighted_score_and_bars(self):
        dash = self._register_login_and_select_career_status(
            self.client_a, "Karthik Reddy", "karthik@example.com", career_status="Fresher"
        )
        csrf = _extract_csrf(dash.get_data(as_text=True))
        start_resp = self.client_a.post(
            "/start",
            data={"csrf_token": csrf, "job_role": "Web Developer", "difficulty": "Beginner", "num_questions": "3"},
            follow_redirects=True,
        )
        csrf_g = _extract_csrf(start_resp.get_data(as_text=True))
        interview_html = self.client_a.post(
            "/confirm-guidelines",
            data={"csrf_token": csrf_g},
            follow_redirects=True,
        ).get_data(as_text=True)
        csrf_iv = _extract_csrf(interview_html)

        sid = None
        for idx in range(3):
            qd = self.client_a.get("/question?format=json").get_json()
            sid = qd["session_id"]
            ans = (
                "First, semantic HTML tags such as header, main, and article clarify page structure for screen readers and SEO. "
                "For example, CSS border-box includes padding and borders inside width, and HTTP GET reads while POST creates data."
            )
            res = self.client_a.post(
                "/answer",
                json={"session_id": sid, "question_id": qd["question"]["id"], "answer_text": ans},
                headers={"X-CSRF-Token": csrf_iv},
            )
            self.assertEqual(res.status_code, 200)

        result_html = self.client_a.get(f"/result/{sid}").get_data(as_text=True)
        self.assertIn("Total Weight: 100%", result_html)
        self.assertNotIn("Weighted 100%", result_html)
        self.assertIn("Overall Weighted Score", result_html)

        criteria_expected = [
            ("Relevance (30%)", 0.30),
            ("Coverage (30%)", 0.30),
            ("Structure (20%)", 0.20),
            ("Clarity (20%)", 0.20),
        ]
        weighted_sum = 0.0
        for label, weight in criteria_expected:
            m = re.search(
                rf'<span>{re.escape(label)}</span><strong>([0-9.]+)%</strong>.*?'
                rf'<div style="width: ([0-9.]+)%"></div>',
                result_html,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(m, f"Missing criterion or bar for {label}")
            displayed_pct = float(m.group(1))
            bar_width = float(m.group(2))
            self.assertEqual(displayed_pct, bar_width)
            weighted_sum += displayed_pct * weight

        expected_overall = round(weighted_sum, 1)
        overall_m = re.search(r'id="overallWeightedScore">([0-9.]+)%</strong>', result_html)
        self.assertIsNotNone(overall_m)
        self.assertEqual(float(overall_m.group(1)), expected_overall)

        ring_m = re.search(r'class="score-ring-center">\s*<strong>([0-9.]+)%</strong>', result_html)
        self.assertIsNotNone(ring_m)
        self.assertEqual(float(ring_m.group(1)), expected_overall)

    def test_14_full_range_scoring_tiers(self):
        q = QUESTIONS_BY_ID["py_beg_1"]
        non_answer = evaluate_answer(q, "I do not know the answer to this question.")
        incorrect_fact = evaluate_answer(
            q,
            "In Python, a list is immutable and cannot change, whereas a tuple is mutable and can be modified.",
        )
        incorrect_offtopic = evaluate_answer(
            q,
            "A Python list is a special database web server used to render HTML stylesheets cleanly.",
        )
        partial = evaluate_answer(
            q,
            "In Python, a list can be modified after creation, whereas a tuple cannot change.",
        )
        average = evaluate_answer(
            q,
            "Lists and tuples store items in Python. A list is mutable so you can append or change items, while a tuple is immutable and uses parentheses so it cannot change.",
        )
        good = evaluate_answer(
            q,
            "In Python, a list is mutable using square brackets so you can modify elements, whereas a tuple is immutable using parentheses. For example, a list fits a dynamic shopping cart while a tuple fits fixed coordinates.",
        )
        excellent = evaluate_answer(
            q,
            "In Python, the main difference between a list and a tuple is mutability. Firstly, a list is mutable and uses square brackets, meaning you can append or modify elements after creation. In contrast, a tuple is immutable and uses parentheses, so its contents cannot change. Because tuples are immutable, they use less memory, are slightly faster to iterate, and can be hashable dictionary keys. For example, I would use a list for a dynamic shopping cart, whereas a tuple works well for fixed GPS coordinates.",
        )

        # Verify exact weighted score math for every single tier
        for res in (non_answer, incorrect_fact, incorrect_offtopic, partial, average, good, excellent):
            expected = round(
                0.30 * res["relevance"]
                + 0.30 * res["coverage"]
                + 0.20 * res["structure"]
                + 0.20 * res["clarity"],
                1,
            )
            self.assertEqual(res["overall_score"], expected)

        # Verify natural full-range band alignment without artificial score floors
        self.assertLessEqual(non_answer["overall_score"], 10.0)
        self.assertLessEqual(incorrect_fact["overall_score"], 40.0)
        self.assertLessEqual(incorrect_offtopic["overall_score"], 40.0)
        self.assertTrue(41.0 <= partial["overall_score"] <= 60.0, partial)
        self.assertTrue(61.0 <= average["overall_score"] <= 75.0, average)
        self.assertTrue(76.0 <= good["overall_score"] <= 85.0, good)
        self.assertGreaterEqual(excellent["overall_score"], 86.0)

        self.assertLess(incorrect_fact["overall_score"], partial["overall_score"])
        self.assertLess(partial["overall_score"], average["overall_score"])
        self.assertLess(average["overall_score"], good["overall_score"])
        self.assertLess(good["overall_score"], excellent["overall_score"])

    def test_15_history_delete_interview_with_isolation(self):
        dash_a = self._register_login_and_select_career_status(
            self.client_a, "Divya Menon", "divya@example.com", career_status="Student"
        )
        dash_b = self._register_login_and_select_career_status(
            self.client_b, "Arjun Patel", "arjun@example.com", career_status="Job Seeker"
        )
        csrf_a = _extract_csrf(dash_a.get_data(as_text=True))
        csrf_b = _extract_csrf(dash_b.get_data(as_text=True))

        # User A completes session 1
        s1_start = self.client_a.post(
            "/start",
            data={"csrf_token": csrf_a, "job_role": "Python Developer", "difficulty": "Beginner", "num_questions": "3"},
            follow_redirects=True,
        )
        iv1_html = self.client_a.post(
            "/confirm-guidelines",
            data={"csrf_token": _extract_csrf(s1_start.get_data(as_text=True))},
            follow_redirects=True,
        ).get_data(as_text=True)
        csrf_iv1 = _extract_csrf(iv1_html)
        sid_completed = None
        for _ in range(3):
            qd = self.client_a.get("/question?format=json").get_json()
            sid_completed = qd["session_id"]
            self.client_a.post(
                "/answer",
                json={
                    "session_id": sid_completed,
                    "question_id": qd["question"]["id"],
                    "answer_text": "First, in Python data structures, lists are mutable whereas tuples are immutable.",
                },
                headers={"X-CSRF-Token": csrf_iv1},
            )

        # User A leaves session 2 unfinished
        s2_start = self.client_a.post(
            "/start",
            data={"csrf_token": csrf_a, "job_role": "Web Developer", "difficulty": "Beginner", "num_questions": "3"},
            follow_redirects=True,
        )
        self.client_a.post(
            "/confirm-guidelines",
            data={"csrf_token": _extract_csrf(s2_start.get_data(as_text=True))},
            follow_redirects=True,
        )
        sid_unfinished = self.client_a.get("/question?format=json").get_json()["session_id"]

        # User B also starts a session that must stay isolated
        s_b = self.client_b.post(
            "/start",
            data={"csrf_token": csrf_b, "job_role": "Data Analyst", "difficulty": "Beginner", "num_questions": "3"},
            follow_redirects=True,
        )
        self.client_b.post(
            "/confirm-guidelines",
            data={"csrf_token": _extract_csrf(s_b.get_data(as_text=True))},
            follow_redirects=True,
        )
        sid_b = self.client_b.get("/question?format=json").get_json()["session_id"]

        history_a = self.client_a.get("/history").get_data(as_text=True)
        for expected in (
            "Sessions (2)",
            f'data-delete-url="/history/delete/{sid_completed}"',
            f'data-delete-url="/history/delete/{sid_unfinished}"',
            "Are you sure you want to delete this interview?",
            "Cancel",
            ">Delete<",
        ):
            self.assertIn(expected, history_a)
        self.assertNotIn("Delete All", history_a)

        # History Profession filter dropdown must exclude "Other" and filter remaining roles properly
        filter_match = re.search(r'<select id="roleFilter"[^>]*>(.*?)</select>', history_a, flags=re.DOTALL)
        self.assertIsNotNone(filter_match)
        filter_options = filter_match.group(1)
        self.assertNotIn('value="Other"', filter_options)
        for role in JOB_ROLES:
            if role != "Other":
                self.assertIn(f'value="{role}"', filter_options)

        filtered_py = self.client_a.get("/history?role=Python+Developer").get_data(as_text=True)
        self.assertIn("Sessions (1)", filtered_py)
        self.assertIn("<td><strong>Python Developer</strong></td>", filtered_py)
        self.assertNotIn("<td><strong>Web Developer</strong></td>", filtered_py)
        self.assertNotIn(f'data-session-row="{sid_unfinished}"', filtered_py)

        # User B cannot delete User A's session
        forbidden_del = self.client_b.post(
            f"/history/delete/{sid_completed}",
            headers={"X-CSRF-Token": csrf_b, "Accept": "application/json"},
        )
        self.assertEqual(forbidden_del.status_code, 403)

        # User A deletes only the completed interview
        del_resp = self.client_a.post(
            f"/history/delete/{sid_completed}",
            headers={"X-CSRF-Token": csrf_a, "Accept": "application/json"},
        )
        self.assertEqual(del_resp.status_code, 200)
        self.assertEqual(del_resp.get_json(), {"deleted": True, "session_id": sid_completed})

        # Verify permanent deletion of session + answers in SQLite, leaving other rows untouched
        conn = sqlite3.connect(self.db_file.name)
        self.assertIsNone(conn.execute("SELECT id FROM interview_sessions WHERE id = ?", (sid_completed,)).fetchone())
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM interview_answers WHERE session_id = ?", (sid_completed,)).fetchone()[0], 0)
        self.assertIsNotNone(conn.execute("SELECT id FROM interview_sessions WHERE id = ?", (sid_unfinished,)).fetchone())
        self.assertIsNotNone(conn.execute("SELECT id FROM interview_sessions WHERE id = ?", (sid_b,)).fetchone())
        conn.close()

        # History updates immediately and deleted result page is inaccessible
        history_after = self.client_a.get("/history").get_data(as_text=True)
        self.assertIn("Sessions (1)", history_after)
        self.assertNotIn(f"/history/delete/{sid_completed}", history_after)
        self.assertIn(f"/history/delete/{sid_unfinished}", history_after)
        self.assertEqual(self.client_a.get(f"/result/{sid_completed}").status_code, 403)

    def test_16_pale_grey_green_background_theme(self):
        css_resp = self.client_a.get("/static/css/style.css")
        self.assertEqual(css_resp.status_code, 200)
        css_text = css_resp.get_data(as_text=True)
        css_resp.close()

        self.assertIn("--page-bg: #F1F6F5;", css_text)
        self.assertIn("background-color: var(--page-bg);", css_text)
        self.assertIn("background: var(--page-bg);", css_text)
        self.assertIn("background: var(--white);", css_text)
        self.assertIn("color: var(--dark-blue);", css_text)

    def test_17_llm_dynamic_questions_followups_evaluation_and_tts(self):
        import io
        import json as json_mod
        from unittest.mock import patch
        import llm_service

        self.assertEqual(llm_service.map_difficulty_for_llm("Beginner"), "Easy")
        self.assertEqual(llm_service.map_difficulty_for_llm("Intermediate"), "Medium")
        self.assertEqual(llm_service.map_difficulty_for_llm("Advanced"), "Hard")

        fake_secret_key = "test-mock-gemini-key-should-never-leak"
        os.environ["GEMINI_API_KEY"] = fake_secret_key
        self.assertTrue(llm_service.is_llm_configured())

        dash = self._register_login_and_select_career_status(
            self.client_a, "Aditi Kulkarni", "aditi@example.com", career_status="Student"
        )
        dash_html = dash.get_data(as_text=True)
        self.assertNotIn(fake_secret_key, dash_html)
        csrf = _extract_csrf(dash_html)

        captured_prompts: list[str] = []

        class _FakeHTTPResponse:
            def __init__(self, payload: dict):
                self._raw = json_mod.dumps({"candidates": [{"content": {"parts": [{"text": json_mod.dumps(payload)}]}}]}).encode("utf-8")

            def read(self):
                return self._raw

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

        def fake_urlopen(req, timeout=15):
            # API key must stay strictly in server headers, never query string
            self.assertNotIn(fake_secret_key, req.full_url)
            self.assertEqual(req.headers.get("X-goog-api-key"), fake_secret_key)
            body = json_mod.loads(req.data.decode("utf-8"))
            prompt = body["contents"][0]["parts"][0]["text"]
            captured_prompts.append(prompt)

            if "Generate exactly 3 unique mock interview questions" in prompt:
                return _FakeHTTPResponse({
                    "questions": [
                        {
                            "category": "Technical",
                            "text": "How does a Python virtual environment keep project packages separate?",
                            "topic_keywords": ["virtual environment", "venv", "dependencies", "packages"],
                            "concepts": [
                                {"label": "Dependency isolation", "terms": ["isolate", "separate", "conflict"]},
                                {"label": "Local packages folder", "terms": ["venv", "packages", "pip"]},
                            ],
                            "ideal_hint": "Explain isolating package versions per project using venv.",
                        },
                        {
                            "category": "Technical",
                            "text": "Why are Python sets useful when checking if an item exists?",
                            "topic_keywords": ["set", "hash", "lookup", "unique"],
                            "concepts": [
                                {"label": "Unique items", "terms": ["unique", "duplicate"]},
                                {"label": "Fast hash lookup", "terms": ["hash", "fast", "o(1)"]},
                            ],
                            "ideal_hint": "Sets remove duplicates and offer fast O(1) lookup.",
                        },
                        {
                            "category": "HR",
                            "text": "Tell me about a time you fixed a tough mistake while working with a team.",
                            "topic_keywords": ["team", "mistake", "communication", "fix"],
                            "concepts": [
                                {"label": "Clear ownership", "terms": ["own", "mistake", "fix"]},
                                {"label": "Team communication", "terms": ["team", "share", "communicate"]},
                            ],
                            "ideal_hint": "Share the issue, how you owned it, and what you learned.",
                        },
                    ]
                })
            if "Generate ONE clear, short follow-up interview question" in prompt:
                return _FakeHTTPResponse({
                    "category": "Technical",
                    "text": "In your answer you mentioned version conflicts; how do you share the exact package list with teammates?",
                    "topic_keywords": ["requirements.txt", "pip freeze", "packages", "team"],
                    "concepts": [{"label": "Requirements file", "terms": ["requirements.txt", "freeze"]}],
                    "ideal_hint": "Mention exporting packages into requirements.txt.",
                })
            # Evaluation call
            if "random off topic bananas" in prompt:
                return _FakeHTTPResponse({
                    "relevance": 5,
                    "coverage": 0,
                    "structure": 10,
                    "clarity": 15,
                    "covered_concepts": [],
                    "missing_concepts": ["Dependency isolation", "Local packages folder"],
                    "positive_points": ["You submitted a spoken response."],
                    "improvements": ["Your answer was off-topic and missed dependency isolation."],
                    "suggestion": "Answer the actual question about Python virtual environments.",
                    "sample_answer": "A Python virtual environment gives each project its own folder for libraries. This stops package version conflicts across projects.",
                    "summary": "Off-topic response that did not answer the question.",
                })
            return _FakeHTTPResponse({
                "relevance": 90,
                "coverage": 80,
                "structure": 85,
                "clarity": 90,
                "covered_concepts": ["Dependency isolation"],
                "missing_concepts": ["requirements.txt export"],
                "positive_points": [
                    "You clearly explained why virtual environments prevent version conflicts.",
                    "Your answer used simple, direct wording.",
                ],
                "improvements": ["Mention how requirements.txt records exact versions."],
                "suggestion": "Add a quick note about sharing requirements.txt with your team.",
                "sample_answer": "A virtual environment isolates packages in a separate folder per project to stop version conflicts. Teams also export packages to requirements.txt so everyone runs matching versions.",
                "summary": "Strong answer covering isolation clearly.",
            })

        with patch("llm_service.urllib.request.urlopen", side_effect=fake_urlopen):
            # Test another role & difficulty mapping (Cloud Engineer + Advanced -> Hard)
            cloud_qs = llm_service.generate_interview_questions("Cloud Engineer", "Advanced", 3)
            self.assertEqual(len(cloud_qs), 3)
            self.assertTrue(any("Cloud Engineer" in p and "'Hard' difficulty" in p for p in captured_prompts))

            # Start Beginner interview -> internally mapped to Easy
            start_resp = self.client_a.post(
                "/start",
                data={"csrf_token": csrf, "job_role": "Python Developer", "difficulty": "Beginner", "num_questions": "3"},
                follow_redirects=True,
            )
            self.assertEqual(start_resp.status_code, 200)
            self.assertTrue(any("Python Developer" in p and "'Easy' difficulty" in p for p in captured_prompts))

            csrf_g = _extract_csrf(start_resp.get_data(as_text=True))
            iv_html = self.client_a.post(
                "/confirm-guidelines",
                data={"csrf_token": csrf_g},
                follow_redirects=True,
            ).get_data(as_text=True)
            self.assertNotIn(fake_secret_key, iv_html)
            self.assertIn("Sample Improved Answer:", iv_html)
            csrf_iv = _extract_csrf(iv_html)

            q1 = self.client_a.get("/question?format=json").get_json()
            sid = q1["session_id"]
            self.assertEqual(q1["question"]["source"], "llm")
            self.assertIn("virtual environment", q1["question"]["text"])
            self.assertFalse(q1["question"]["is_followup"])

            # /tts must support dynamic LLM-generated question IDs
            with patch("app.synthesize_indian_speech", return_value=b"ID3mock") as mock_tts:
                tts_r = self.client_a.post(
                    "/tts",
                    json={"session_id": sid, "question_id": q1["question"]["id"]},
                    headers={"X-CSRF-Token": csrf_iv},
                )
                self.assertEqual(tts_r.status_code, 200)
                mock_tts.assert_called_once_with(q1["question"]["text"])

            # Answer Q1 cleanly -> triggers LLM evaluation + follow-up generation for Q2
            ans1 = self.client_a.post(
                "/answer",
                json={
                    "session_id": sid,
                    "question_id": q1["question"]["id"],
                    "answer_text": "A Python virtual environment creates an isolated folder so projects avoid version conflicts between packages.",
                },
                headers={"X-CSRF-Token": csrf_iv},
            )
            self.assertEqual(ans1.status_code, 200)
            ev1 = ans1.get_json()["evaluation"]
            self.assertEqual(ev1["evaluation_source"], "llm")
            # 0.30*90 + 0.30*80 + 0.20*85 + 0.20*90 = 27 + 24 + 17 + 18 = 86.0
            self.assertEqual(ev1["overall_score"], 86.0)
            self.assertIn("requirements.txt", ev1["sample_answer"])

            # Verify Q2 is now the dynamic contextual follow-up!
            q2 = self.client_a.get(f"/question?session_id={sid}&format=json").get_json()
            self.assertTrue(q2["question"]["is_followup"])
            self.assertIn("exact package list", q2["question"]["text"])

            # Answer Q2 with irrelevant text -> receives low score (< 20)
            ans2 = self.client_a.post(
                "/answer",
                json={
                    "session_id": sid,
                    "question_id": q2["question"]["id"],
                    "answer_text": "random off topic bananas and sunny weather today",
                },
                headers={"X-CSRF-Token": csrf_iv},
            )
            self.assertEqual(ans2.status_code, 200)
            ev2 = ans2.get_json()["evaluation"]
            self.assertLess(ev2["overall_score"], 20.0)

            # Complete Q3 (HR question)
            q3 = self.client_a.get(f"/question?session_id={sid}&format=json").get_json()
            self.assertEqual(q3["question"]["category"], "HR")
            ans3 = self.client_a.post(
                "/answer",
                json={
                    "session_id": sid,
                    "question_id": q3["question"]["id"],
                    "answer_text": "When our build broke, I owned the mistake, communicated clearly with teammates, and fixed the bug.",
                },
                headers={"X-CSRF-Token": csrf_iv},
            )
            self.assertTrue(ans3.get_json()["is_completed"])

        # Final results & history must work cleanly for dynamic LLM sessions
        result_html = self.client_a.get(f"/result/{sid}").get_data(as_text=True)
        self.assertIn("Overall Weighted Score", result_html)
        self.assertNotIn(fake_secret_key, result_html)
        history_html = self.client_a.get("/history").get_data(as_text=True)
        self.assertIn("Completed Interviews &amp; Previous Results (1)", history_html)

    def test_18_llm_failure_timeout_and_missing_key_fallback(self):
        from unittest.mock import patch
        import llm_service

        dash = self._register_login_and_select_career_status(
            self.client_a, "Kiran Rao", "kiran@example.com", career_status="Fresher"
        )
        csrf = _extract_csrf(dash.get_data(as_text=True))

        # Case 1: GEMINI_API_KEY configured, but API times out / errors
        os.environ["GEMINI_API_KEY"] = "test-broken-gemini-key"
        with patch("llm_service.urllib.request.urlopen", side_effect=TimeoutError("timed out")):
            start_resp = self.client_a.post(
                "/start",
                data={"csrf_token": csrf, "job_role": "Python Developer", "difficulty": "Beginner", "num_questions": "3"},
                follow_redirects=True,
            )
            self.assertEqual(start_resp.status_code, 200)
            csrf_g = _extract_csrf(start_resp.get_data(as_text=True))
            iv_html = self.client_a.post(
                "/confirm-guidelines",
                data={"csrf_token": csrf_g},
                follow_redirects=True,
            ).get_data(as_text=True)
            csrf_iv = _extract_csrf(iv_html)

            q1 = self.client_a.get("/question?format=json").get_json()
            self.assertEqual(q1["question"]["source"], "bank")
            self.assertIn(q1["question"]["id"], QUESTIONS_BY_ID)

            ans_resp = self.client_a.post(
                "/answer",
                json={
                    "session_id": q1["session_id"],
                    "question_id": q1["question"]["id"],
                    "answer_text": "In Python, lists are mutable whereas tuples are immutable and cannot change.",
                },
                headers={"X-CSRF-Token": csrf_iv},
            )
            self.assertEqual(ans_resp.status_code, 200)
            ev = ans_resp.get_json()["evaluation"]
            self.assertEqual(ev["evaluation_source"], "rule_based")
            self.assertEqual(ev["sample_answer"], "")
            self.assertGreater(ev["overall_score"], 0.0)

    def test_19_feedback_loading_states_and_non_zero_short_meaningful_answers(self):
        # 1. Verify frontend timeout guards, retry handling, duplicate-submit locks, and bfcache recovery
        root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        interview_js_path = os.path.join(root_dir, "static", "js", "interview.js")
        main_js_path = os.path.join(root_dir, "static", "js", "main.js")
        with open(interview_js_path, "r", encoding="utf-8") as fh:
            interview_js = fh.read()
        with open(main_js_path, "r", encoding="utf-8") as fh:
            main_js = fh.read()

        self.assertIn("AbortController", interview_js)
        self.assertIn("isSubmitting", interview_js)
        self.assertIn("isLoadingNext", interview_js)
        self.assertIn("fetchJsonWithTimeout", interview_js)
        self.assertIn("Preparing Feedback...", interview_js)
        self.assertIn("createRecognitionInstance", interview_js)
        self.assertIn("onaudiostart", interview_js)
        self.assertIn("onspeechstart", interview_js)
        self.assertIn("noVoiceTimer", interview_js)
        self.assertIn("pageshow", main_js)

        # 2. Verify meaningful partial/acronym answers never get wiped to 0%
        q_py = QUESTIONS_BY_ID["py_beg_1"]
        q_java = QUESTIONS_BY_ID["java_beg_2"]
        q_da = QUESTIONS_BY_ID["da_int_3"]

        uncertain_but_real = evaluate_answer(
            q_py, "I am not sure of all details, but lists are mutable."
        )
        self.assertGreater(uncertain_but_real["overall_score"], 15.0, uncertain_but_real)
        self.assertIn("Mutability difference", uncertain_but_real["covered_concepts"])

        acronym_answer = evaluate_answer(q_java, "JDK JRE JVM HTML CSS SQL")
        self.assertGreater(acronym_answer["overall_score"], 10.0, acronym_answer)

        concise_correct = evaluate_answer(
            q_py, "Lists can be modified using square brackets while tuples stay fixed."
        )
        self.assertGreaterEqual(concise_correct["overall_score"], 40.0, concise_correct)

        concise_da = evaluate_answer(
            q_da,
            "Correlation means two things move together, while causation means one thing actually causes the other.",
        )
        self.assertGreater(concise_da["overall_score"], 25.0, concise_da)

        # Genuine non-answers and gibberish remain near 0%
        self.assertEqual(evaluate_answer(q_py, "I don't know.")["overall_score"], 0.0)
        self.assertLessEqual(evaluate_answer(q_py, "xyz qwrty zxcvb mnbvc qwfp")["overall_score"], 5.0)

        # Plural silent-e nouns ("values") still stem cleanly, and reversed shallow/deep claims stay <= 40%
        q_eq = QUESTIONS_BY_ID["py_beg_4"]
        eq_res = evaluate_answer(
            q_eq,
            "The == operator checks if values match, while is checks if both variables point to the same object.",
        )
        self.assertIn("Value equality (==)", eq_res["covered_concepts"])
        self.assertGreaterEqual(eq_res["overall_score"], 45.0, eq_res)

        q_copy = QUESTIONS_BY_ID["py_adv_4"]
        reversed_copy = evaluate_answer(
            q_copy,
            "A shallow copy clones nested objects independently, while a deep copy only copies one reference.",
        )
        self.assertLessEqual(reversed_copy["overall_score"], 40.0, reversed_copy)

    def test_20_question_uniqueness_paraphrase_blocking_skills_and_cross_session(self):
        from unittest.mock import patch
        import json as _json
        import llm_service
        from questions import are_questions_similar

        # 1. Semantic similarity catches paraphrased questions while allowing distinct topics
        self.assertTrue(
            are_questions_similar(
                "What is the difference between a list and a tuple in Python?",
                "How do Python lists and tuples differ from each other?",
            )
        )
        self.assertFalse(
            are_questions_similar(
                "What is the difference between a list and a tuple in Python?",
                "How does a Python dictionary store data using hashing?",
            )
        )

        # 2. All active professions generate 10 unique questions across every difficulty with zero repeats
        for role in JOB_ROLES:
            if role == "Other":
                continue
            for diff in DIFFICULTY_LEVELS:
                picked = select_questions_for_interview(role, diff, 10)
                self.assertEqual(len(picked), 10, f"Short bank for {role}/{diff}")
                self.assertEqual(len({q["id"] for q in picked}), 10)
                for i in range(len(picked)):
                    for j in range(i + 1, len(picked)):
                        self.assertFalse(
                            are_questions_similar(picked[i]["text"], picked[j]["text"]),
                            f"Near duplicate within {role}/{diff}: {picked[i]['id']} vs {picked[j]['id']}",
                        )

        # 3. Skill matching prioritizes relevant skill topics
        skill_picked = select_questions_for_interview(
            "Data Analyst", "Advanced", 3, skills="ELT, warehouse, Simpson"
        )
        skill_ids = {q["id"] for q in skill_picked}
        self.assertTrue("da_adv_5" in skill_ids or "da_adv_6" in skill_ids, skill_ids)

        # 4. Consecutive interviews for the same user & role do not repeat previous completed questions
        dash = self._register_login_and_select_career_status(
            self.client_a, "Rohan Mehta", "rohan@example.com", career_status="Job Seeker"
        )
        csrf = _extract_csrf(dash.get_data(as_text=True))

        def _run_5q_session(csrf_tok):
            start_r = self.client_a.post(
                "/start",
                data={"csrf_token": csrf_tok, "job_role": "Python Developer", "difficulty": "Beginner", "num_questions": "5"},
                follow_redirects=True,
            )
            csrf_g = _extract_csrf(start_r.get_data(as_text=True))
            iv_html = self.client_a.post(
                "/confirm-guidelines",
                data={"csrf_token": csrf_g},
                follow_redirects=True,
            ).get_data(as_text=True)
            csrf_iv = _extract_csrf(iv_html)
            asked = []
            for _ in range(5):
                qd = self.client_a.get("/question?format=json").get_json()
                asked.append(qd["question"]["id"])
                self.client_a.post(
                    "/answer",
                    json={
                        "session_id": qd["session_id"],
                        "question_id": qd["question"]["id"],
                        "answer_text": "Lists are mutable whereas tuples stay fixed, and sets allow fast lookup.",
                    },
                    headers={"X-CSRF-Token": csrf_iv},
                )
            return asked

        first_session_qids = _run_5q_session(csrf)
        second_session_qids = _run_5q_session(csrf)
        self.assertEqual(len(set(first_session_qids)), 5)
        self.assertEqual(len(set(second_session_qids)), 5)
        self.assertEqual(
            set(first_session_qids) & set(second_session_qids),
            set(),
            f"Repeated questions across interviews: {first_session_qids} vs {second_session_qids}",
        )

        # 5. LLM generator rejects paraphrased duplicates and automatically requests replacements
        class _FakeResp:
            def __init__(self, payload):
                self._raw = _json.dumps({
                    "candidates": [{"content": {"parts": [{"text": _json.dumps(payload)}]}}]
                }).encode("utf-8")

            def read(self):
                return self._raw

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        call_count = 0

        def _fake_urlopen(req, timeout=10):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return _FakeResp({
                    "questions": [
                        {"category": "Technical", "text": "What is the difference between a list and a tuple in Python?", "topic_keywords": ["list", "tuple", "mutability"], "concepts": [{"label": "Mutability", "terms": ["mutable", "immutable"]}], "ideal_hint": "Lists change."},
                        {"category": "Technical", "text": "How do Python lists and tuples differ from each other?", "topic_keywords": ["list", "tuple", "difference"], "concepts": [{"label": "Mutability", "terms": ["mutable", "immutable"]}], "ideal_hint": "Lists change."},
                        {"category": "HR", "text": "How do you prioritize bugs before a release deadline?", "topic_keywords": ["bugs", "priority", "deadline"], "concepts": [{"label": "Triage", "terms": ["severity", "impact"]}], "ideal_hint": "Focus on impact."},
                    ]
                })
            return _FakeResp({
                "questions": [
                    {"category": "Technical", "text": "How do Python generators yield values lazily without storing everything in memory?", "topic_keywords": ["generator", "yield", "memory"], "concepts": [{"label": "Lazy iteration", "terms": ["yield", "lazy"]}], "ideal_hint": "Use yield."},
                ]
            })

        os.environ["GEMINI_API_KEY"] = "test-dup-mock-gemini-key"
        with patch("llm_service.urllib.request.urlopen", side_effect=_fake_urlopen):
            generated = llm_service.generate_interview_questions("Python Developer", "Intermediate", 3)
            self.assertGreaterEqual(call_count, 2, "Expected automatic replacement retry after duplicate removal")
            self.assertEqual(len(generated), 3)
            gen_texts = [q["text"] for q in generated]
            self.assertTrue(any("generators yield" in t for t in gen_texts), gen_texts)
            self.assertEqual(sum(1 for t in gen_texts if "list" in t and "tuple" in t), 1, gen_texts)

        # 6. Follow-up duplicate checker allows contextual keyword extension while rejecting real repeats
        from questions import is_followup_duplicate

        q_parent = "What is the difference between a list and a tuple in Python?"
        q_dict = "How does a Python dictionary store data? Why is finding a value by its key usually so fast?"
        valid_followup_text = (
            "That's a great point about tuples being usable as dictionary keys! "
            "Can you explain why a list cannot be used as a dictionary key?"
        )
        paraphrase_followup_text = "How do Python lists and tuples differ from each other?"
        minimal_reword_text = "Briefly explain Python lists and tuples?"
        repeated_other_text = "Explain how a Python dictionary stores keys and values?"

        self.assertFalse(is_followup_duplicate(valid_followup_text, q_parent))
        self.assertTrue(is_followup_duplicate(paraphrase_followup_text, q_parent))
        self.assertTrue(is_followup_duplicate(minimal_reword_text, q_parent))
        self.assertTrue(is_followup_duplicate(repeated_other_text, q_dict))

        prev_q_obj = {"id": "py_beg_1", "role": "Python Developer", "difficulty": "Beginner", "category": "Technical", "text": q_parent}
        valid_ans = "Lists are mutable using square brackets, while tuples are immutable and can be dictionary keys."

        with patch(
            "llm_service.urllib.request.urlopen",
            return_value=_FakeResp({
                "category": "Technical",
                "text": valid_followup_text,
                "topic_keywords": ["dictionary keys", "hashable", "mutability"],
                "concepts": [{"label": "Hashability", "terms": ["hashable", "immutable"]}],
                "ideal_hint": "Dictionary keys must be immutable and hashable.",
            }),
        ):
            fu_accepted = llm_service.generate_followup_question(
                "Python Developer", "Beginner", prev_q_obj, valid_ans, [q_parent, q_dict]
            )
            self.assertIsNotNone(fu_accepted)
            self.assertEqual(fu_accepted["text"], valid_followup_text)

        with patch(
            "llm_service.urllib.request.urlopen",
            return_value=_FakeResp({
                "category": "Technical",
                "text": paraphrase_followup_text,
                "topic_keywords": ["list", "tuple", "difference"],
                "concepts": [{"label": "Mutability", "terms": ["mutable", "immutable"]}],
                "ideal_hint": "Lists change and tuples stay fixed.",
            }),
        ):
            fu_rejected = llm_service.generate_followup_question(
                "Python Developer", "Beginner", prev_q_obj, valid_ans, [q_parent, q_dict]
            )
            self.assertIsNone(fu_rejected)

    def test_21_overall_interview_performance_review_complete_history(self):
        dash = self._register_login_and_select_career_status(
            self.client_a, "Sneha Nair", "sneha@example.com", career_status="Student"
        )
        csrf = _extract_csrf(dash.get_data(as_text=True))

        # 0 completed interviews shows exact empty message for Overall Interview Performance Review
        empty_res = self.client_a.get("/result")
        self.assertEqual(empty_res.status_code, 200)
        self.assertIn(
            "No completed interviews yet. Complete your first mock interview to see your overall performance review.",
            empty_res.get_data(as_text=True),
        )

        # Complete 4 interviews chronologically (from weak/early to strong/latest) + 1 unfinished session
        def _complete_session(answer_text):
            sr = self.client_a.post(
                "/start",
                data={"csrf_token": csrf, "job_role": "Python Developer", "difficulty": "Beginner", "num_questions": "3"},
                follow_redirects=True,
            )
            cg = _extract_csrf(sr.get_data(as_text=True))
            ih = self.client_a.post("/confirm-guidelines", data={"csrf_token": cg}, follow_redirects=True).get_data(as_text=True)
            civ = _extract_csrf(ih)
            sid = None
            for _ in range(3):
                qd = self.client_a.get("/question?format=json").get_json()
                sid = qd["session_id"]
                self.client_a.post(
                    "/answer",
                    json={"session_id": sid, "question_id": qd["question"]["id"], "answer_text": answer_text},
                    headers={"X-CSRF-Token": civ},
                )
            return sid

        s1 = _complete_session("I don't know the answer to this question.")
        s2 = _complete_session("In Python a list can be modified while a tuple stays fixed.")
        s3 = _complete_session(
            "Firstly, Python lists use square brackets and are mutable, whereas tuples use parentheses and are immutable. "
            "For example, use a list for dynamic shopping items."
        )
        s4 = _complete_session(
            "Firstly, in Python a list is mutable with square brackets, while a tuple is immutable with parentheses, "
            "a dictionary hashes key-value pairs for O(1) lookup, sets keep unique items, try-except handles specific errors safely, "
            "and list comprehensions filter iterables cleanly. For example, fixed coordinates suit tuples whereas dynamic carts suit lists."
        )

        # Create 1 unfinished session (1 of 3 answered) that MUST be excluded from Overall Review
        sr_inc = self.client_a.post(
            "/start",
            data={"csrf_token": csrf, "job_role": "Web Developer", "difficulty": "Beginner", "num_questions": "3"},
            follow_redirects=True,
        )
        self.client_a.post("/confirm-guidelines", data={"csrf_token": _extract_csrf(sr_inc.get_data(as_text=True))})
        q_inc = self.client_a.get("/question?format=json").get_json()
        inc_sid = q_inc["session_id"]
        self.client_a.post(
            "/answer",
            json={"session_id": inc_sid, "question_id": q_inc["question"]["id"], "answer_text": "Semantic HTML improves SEO."},
            headers={"X-CSRF-Token": csrf},
        )

        # Verify SQLite completed rows & computed averages across ALL 4 completed sessions
        conn = sqlite3.connect(self.db_file.name)
        conn.row_factory = sqlite3.Row
        completed_rows = conn.execute(
            "SELECT * FROM interview_sessions WHERE id IN (?, ?, ?, ?) ORDER BY id ASC",
            (s1, s2, s3, s4),
        ).fetchall()
        conn.close()
        self.assertEqual(len(completed_rows), 4)

        session_scores = [
            round(
                0.30 * r["avg_relevance"] + 0.30 * r["avg_coverage"] + 0.20 * r["avg_structure"] + 0.20 * r["avg_clarity"],
                1,
            )
            for r in completed_rows
        ]
        expected_avg = round(sum(session_scores) / 4.0, 1)
        expected_high = max(session_scores)
        expected_low = min(session_scores)

        # Inspect /result/<s1> (oldest session) -> preserves Individual Review for s1 AND Overall Review for ALL 4
        r1_html = self.client_a.get(f"/result/{s1}").get_data(as_text=True)
        self.assertIn("Overall Interview Performance Review", r1_html)
        self.assertIn("All 4 Completed Interviews", r1_html)
        self.assertIn('id="overallTotalCompleted">4</strong>', r1_html)
        self.assertIn(f'id="overallAvgScore">{expected_avg}%</strong>', r1_html)
        self.assertIn(f'id="overallHighestScore">{expected_high}%</strong>', r1_html)
        self.assertIn(f'id="overallLowestScore">{expected_low}%</strong>', r1_html)
        self.assertIn('id="performanceProgressionChart"', r1_html)
        self.assertIn('id="overallStrongestAreas"', r1_html)
        self.assertIn('id="overallImprovementAreas"', r1_html)

        # Progression must contain all 4 sessions (#1..#4) chronologically and NOT the incomplete session
        for label in ("#1", "#2", "#3", "#4"):
            self.assertIn(f'<span class="chip-order">{label}</span>', r1_html)
        self.assertNotIn("Web Developer (Beginner)", r1_html)

        # Individual review score ring on /result/<s1> still reflects Session 1 specifically (not the 4-session avg)
        s1_ring = re.search(r'class="score-ring-center">\s*<strong>([0-9.]+)%</strong>', r1_html)
        self.assertIsNotNone(s1_ring)
        self.assertEqual(float(s1_ring.group(1)), session_scores[0])

        # Verify summary sentence count (3 to 5 short sentences)
        summary_m = re.search(r'id="overallSummaryText">(.*?)</p>', r1_html, flags=re.DOTALL)
        self.assertIsNotNone(summary_m)
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", summary_m.group(1).strip()) if s.strip()]
        self.assertTrue(3 <= len(sentences) <= 5, f"Unexpected summary sentence count: {sentences}")

        # Safely handles missing/None criterion score without treating missing values as 0.0
        from unittest.mock import patch
        import database as _db

        real_history = _db.get_completed_interview_history_for_review(
            _db.get_user_by_email("sneha@example.com")["id"]
        )
        modified_answers = [
            {**a, "structure_score": None} if int(a["session_id"]) == s2 else a
            for a in real_history["answers"]
        ]
        modified_sessions = [
            {**s, "avg_structure": None} if int(s["id"]) == s2 else s
            for s in real_history["sessions"]
        ]
        other_str_vals = [r["avg_structure"] for r in completed_rows if r["id"] != s2]
        expected_str_without_s2 = round(sum(other_str_vals) / len(other_str_vals), 1)

        with patch(
            "database.get_completed_interview_history_for_review",
            return_value={"sessions": modified_sessions, "answers": modified_answers},
        ):
            r_null_safe = self.client_a.get(f"/result/{s4}").get_data(as_text=True)
            self.assertIn(f'id="overallAvgStructure">{expected_str_without_s2}%</strong>', r_null_safe)

        # User B isolation: cannot access User A's report and sees empty Overall Review
        self._register_login_and_select_career_status(
            self.client_b, "Karan Malhotra", "karan@example.com", career_status="Fresher"
        )
        self.assertEqual(self.client_b.get(f"/result/{s4}").status_code, 403)
        b_res = self.client_b.get("/result").get_data(as_text=True)
        self.assertIn(
            "No completed interviews yet. Complete your first mock interview to see your overall performance review.",
            b_res,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

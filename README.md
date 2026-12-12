# COGNIFY AI — Smart Mock Interview & Performance Assessment System

An intelligent voice-interactive mock interview web application built with **Python (Flask), SQLite, HTML/CSS/JavaScript, Microsoft Edge Neural TTS (`edge-tts`), and Web Speech API (`SpeechRecognition`)**.

## Features

- **Authentication & Career Personalization**: Secure registration and login with unique email validation, Werkzeug password hashing, CSRF protection, Career Status selection (`Student`, `Fresher`, `Job Seeker`, `Working Professional`), and Profile & Settings management.
- **Role-Based Technical Interviews**: Supports **Software Developer**, **Web Developer**, **Python Developer**, **Java Developer**, **Data Analyst**, **Data Scientist**, **AI/ML Engineer**, **Cloud Engineer**, **Cybersecurity Engineer**, and **Database Administrator** across **Beginner**, **Intermediate**, and **Advanced** difficulty levels.
- **Natural Indian English AI Voice (`en-IN`)**:
  - Speaks simplified interview questions using one consistent Indian English female neural voice (`en-IN-NeerjaExpressiveNeural` via `edge-tts`) at a clear, moderate speed (`-12%`), with cached **Replay Question** and **Stop Audio** controls.
  - Captures spoken responses via microphone using the Web Speech API (`en-IN`) with live speech preview and read-only transcript review.
- **Fair Weighted Evaluation & Concise Feedback**:
  - Evaluates every answer independently across **Relevance (30%)**, **Coverage (30%)**, **Structure (20%)**, and **Clarity (20%)** (`0–100` scoring range).
  - Provides immediate per-question score breakdown plus aggregated overall score, Rubric Breakdown (`Total Weight: 100%`), short **Strengths / Weaknesses / Next Steps**, private **History** with individual interview deletion, and private **Results** statistics.

## Project Structure

```text
ai-mock-interviewer/
├── app.py                  # Flask app factory, routes, CSRF, and /tts endpoint
├── database.py             # SQLite schema initialization and user-scoped queries
├── evaluator.py            # Weighted rubric scoring and concise feedback engine
├── questions.py            # Role-based question bank and rubric concepts
├── voice_tts.py            # Indian English neural TTS  with caching
├── requirements.txt        # Python dependencies (Flask)
├── .env.example            # Environment variable placeholders
├── .gitignore              # Excludes .venv, secrets, local DB, and caches
├── templates/              # Jinja2 HTML templates (and shared logo partial)
├── static/                 # Stylesheets (style.css) and client JS (interview.js, main.js)
└── tests/                  # Automated unit and integration test suite
```

## Setup & Running Locally

1. **Create and activate a virtual environment**

   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS/Linux:
   source .venv/bin/activate
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables (optional)**

   Copy `.env.example` to `.env` and set your own `MOCK_INTERVIEWER_SECRET_KEY`. If omitted, `app.py` generates a local secret key automatically inside `database/.secret_key` (excluded from Git) and initializes `database/interviewer.db`.

4. **Start the application**

   ```bash
   python app.py
   ```

   Open **http://127.0.0.1:5000** in Google Chrome or Microsoft Edge.
## 🚀 Live Demo

**Try COGNIFY AI:** [Open Live Website](https://your-actual-render-url.onrender.com)

## Running Tests

```bash
python -m unittest discover -s tests -v
```

# CVCheckPro

A Django web application for analyzing and scoring resumes (`.pdf`, `.docx`, `.txt`) using NLP (`spaCy`) and machine learning (`scikit-learn`), with user accounts, email OTP verification, and an analysis history dashboard.

## Features

- **Resume Upload & Parsing:** Supports PDF (`PyPDF2`), DOCX (`python-docx`), and TXT files.
- **Skill & Entity Extraction:** Detects common technical/soft skills and extracts named entities (`ORG`, `PERSON`, `GPE`) with `spaCy` (`en_core_web_sm`).
- **Scoring & Feedback:** Predicts a resume score (0–100) using a trained `RandomForestRegressor` pipeline (`core/resume_scorer.joblib`) with rule-based fallback scoring and actionable suggestions.
- **Dashboard & History:** Tracks past resume scores over time per user account.
- **Auth & Verification:** Signup with OTP verification, login, password reset flow, and contact form.

## Tech Stack

- **Backend:** Django 4.2, SQLite
- **NLP & ML:** spaCy, scikit-learn, pandas, numpy, joblib
- **Document Parsing:** PyPDF2, python-docx
- **Frontend:** HTML, CSS, JavaScript

## Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/vrusha-patel/CVCheckPro.git
   cd CVCheckPro
   ```

2. **Create a virtual environment & install dependencies**
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate

   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

3. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

4. **Start the development server**
   ```bash
   python manage.py runserver
   ```

   Open http://127.0.0.1:8000/ in your browser.

## Environment Variables (Optional)

By default, emails (signup/reset OTPs) print to the terminal using Django's console email backend. To send real emails via Gmail SMTP, set these environment variables (see `.env.example`):

- `DJANGO_SECRET_KEY` — custom Django secret key
- `DJANGO_DEBUG` — `True` or `False` (defaults to `True`)
- `EMAIL_HOST` — defaults to `smtp.gmail.com`
- `EMAIL_PORT` — defaults to `587`
- `EMAIL_USE_TLS` — defaults to `True`
- `EMAIL_HOST_USER` — your Gmail address
- `EMAIL_HOST_PASSWORD` — your 16-character Gmail App Password

## Retraining / Evaluating the Model

```bash
python core/train_model.py
python core/evaluate.py
```

## Project Structure

```
CVCheckPro/
├── config/          # Django project settings & root URLs
├── core/            # Models, views, URLs, ML training & dataset
├── static/          # CSS, JS, and images
├── templates/       # HTML templates
├── manage.py
└── requirements.txt
```

# CVCheckPro

CVCheckPro is a Django-based web application that analyzes and scores resumes in PDF, DOCX, and TXT formats using Natural Language Processing (NLP) and Machine Learning.

The application uses spaCy for skill and named entity extraction and a trained Scikit-learn model for resume scoring. It also provides user authentication, email OTP verification, feedback suggestions, and an analysis history dashboard.

## Features

- **Resume Upload and Parsing:** Upload and extract text from PDF (`PyPDF2`), DOCX (`python-docx`), and TXT resume files.
- **Skill and Entity Extraction:** Identifies common technical and soft skills and extracts named entities such as organizations (`ORG`), people (`PERSON`), and geographical locations (`GPE`) using spaCy's `en_core_web_sm` model.
- **Resume Scoring and Feedback:** Generates a resume score between 0 and 100 using a trained `RandomForestRegressor` pipeline. If model-based scoring is unavailable, the application uses rule-based fallback scoring and provides suggestions for improvement.
- **Dashboard and Analysis History:** Allows users to view previous resume analyses and track their scores over time.
- **User Authentication and Verification:** Includes user registration with OTP verification, login, password reset functionality, and a contact form.

## Tech Stack

| Category | Technologies |
|---|---|
| Backend | Python, Django 4.2 |
| Database | SQLite |
| NLP | spaCy |
| Machine Learning | scikit-learn, RandomForestRegressor |
| Data Processing | pandas, NumPy |
| Model Persistence | joblib |
| Document Parsing | PyPDF2, python-docx |
| Frontend | HTML, CSS, JavaScript |

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/vrusha-patel/CVCheckPro.git
cd CVCheckPro
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Download the required spaCy language model:

```bash
python -m spacy download en_core_web_sm
```

### 4. Run database migrations

```bash
python manage.py migrate
```

### 5. Start the development server

```bash
python manage.py runserver
```

Open the application in your browser:

`http://127.0.0.1:8000/`

## Environment Variables

By default, the application uses Django's console email backend, which prints email content, including signup and password-reset OTPs, in the terminal.

To configure Gmail SMTP for sending real emails, set the following environment variables. Refer to `.env.example` for the configuration format.

| Variable | Description |
|---|---|
| `DJANGO_SECRET_KEY` | Custom Django secret key |
| `DJANGO_DEBUG` | Enables or disables debug mode (defaults to `True`) |
| `EMAIL_HOST` | SMTP server hostname (defaults to `smtp.gmail.com`) |
| `EMAIL_PORT` | SMTP server port (defaults to `587`) |
| `EMAIL_USE_TLS` | Enables TLS (defaults to `True`) |
| `EMAIL_HOST_USER` | Gmail email address |
| `EMAIL_HOST_PASSWORD` | Gmail App Password |

**Security Note:** Do not commit actual secret keys, email passwords, or other sensitive credentials to the repository.

## Retraining and Evaluating the Model

The model can be retrained and evaluated using the following scripts:

**Train the model:**

```bash
python core/train_model.py
```

**Evaluate the model:**

```bash
python core/evaluate.py
```

The trained model pipeline is stored at:

`core/resume_scorer.joblib`

## Project Structure

```text
CVCheckPro/
├── config/          # Django project settings and root URLs
├── core/            # Application logic, models, views, URLs,
│                    # ML training scripts, and dataset
├── static/          # CSS, JavaScript, and images
├── templates/       # HTML templates
├── manage.py        # Django management utility
└── requirements.txt # Project dependencies
```

## Limitations

- The generated resume score is an indicative assessment and does not guarantee ATS selection or recruitment.
- Skill and entity extraction depends on the resume text and the capabilities of the NLP model.
- Resume analysis results may vary depending on document formatting and the information provided.

## Project Goal

The goal of CVCheckPro is to provide an accessible resume analysis tool that combines NLP and Machine Learning to help users understand their resumes and identify potential areas for improvement.

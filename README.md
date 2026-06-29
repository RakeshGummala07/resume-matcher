# Resume-Job Matching Engine

A **production-ready ML-powered REST API** that intelligently matches resumes against job descriptions using TF-IDF cosine similarity and spaCy NLP.

---

## Features

| Feature | Details |
|---|---|
| **File Upload** | Accepts `.pdf` and `.docx` for both resume and job description |
| **Text Extraction** | `pdfminer.six` for PDF, `python-docx` for DOCX |
| **NLP Pipeline** | Clean → Tokenise → Remove stop words → Lemmatise (spaCy) |
| **Vectorisation** | TF-IDF with configurable n-grams and max features |
| **Similarity** | Cosine similarity score (0–100 %) |
| **Skill Analysis** | Matching skills, missing skills via curated taxonomy |
| **Suggestions** | Actionable recommendations tailored to the match score |
| **Persistence** | Saves all uploads to disk with UUID filenames |
| **Prediction Log** | Every result appended to `logs/predictions.jsonl` |
| **Validation** | Pydantic v2 + FastAPI input validation |
| **Error Handling** | Global exception handlers with structured JSON errors |


---

## Project Structure

```
resume-matcher/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── health_router.py      # GET /health
│   │   └── match_router.py       # POST /api/v1/match
│   ├── models/
│   │   ├── __init__.py
│   │   └── matching_engine.py    # Orchestrator
│   ├── services/
│   │   ├── __init__.py
│   │   ├── nlp_service.py        # spaCy preprocessing
│   │   ├── vectorizer_service.py # TF-IDF + cosine similarity
│   │   ├── skill_matcher.py      # Skill taxonomy matching + suggestions
│   │   └── prediction_logger.py  # JSONL prediction log
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── match_schema.py       # Pydantic models
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── file_parser.py        # PDF / DOCX text extraction
│   │   ├── file_saver.py         # Async file persistence
│   │   └── logger.py             # Rotating file + console logger
│   ├── config.py                 # Pydantic-settings configuration
│   └── main.py                   # FastAPI application factory
├── data/                         # Reserved for static datasets
├── uploads/
│   ├── resumes/                  # Saved resume files
│   └── jobs/                     # Saved job description files
├── logs/
│   ├── app.log                   # Application log (rotating)
│   └── predictions.jsonl         # Per-request prediction log
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_nlp_service.py
│   ├── test_skill_matcher.py
│   ├── test_vectorizer_service.py
│   └── test_file_parser.py
├── requirements.txt
├── pytest.ini

```

---

## Quick Start (Local)

### Prerequisites
- Python 3.12
- `pip`

### Setup

```bash
# 1. Clone / enter the project
cd resume-matcher

# 2. Create virtual environment
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Download spaCy model
python -m spacy download en_core_web_sm



# 5. Run the server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open **http://localhost:8000/docs** for the interactive Swagger UI.

### Run Tests

```bash
pytest
```

---

## API Reference

### `GET /health`

```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

### `POST /api/v1/match`

**Form fields (multipart/form-data):**

| Field | Type | Description |
|---|---|---|
| `resume` | file | Resume file (`.pdf` or `.docx`) |
| `job_description` | file | Job description file (`.pdf` or `.docx`) |

**Response `200 OK`:**

```json
{
  "match_score": 72.4,
  "matching_skills": ["python", "docker", "machine learning", "sql"],
  "missing_skills": ["kubernetes", "terraform"],
  "suggestions": [
    "Your resume is a moderate match. Incorporate more keywords from the job description.",
    "Add 'kubernetes' to your resume if you have experience with it.",
    "Add 'terraform' to your resume if you have experience with it.",
    "You already demonstrate strong alignment in: python, docker. Quantify these with metrics.",
    "Use action verbs and quantify impact (e.g., 'reduced latency by 30%')."
  ],
  "resume_file": "uploads/resumes/abc123def456.docx",
  "job_file": "uploads/jobs/789ghi012jkl.docx"
}
```

**cURL example:**

```bash
curl -X POST http://localhost:8000/api/v1/match \
  -F "resume=@/path/to/resume.pdf" \
  -F "job_description=@/path/to/job.pdf"
```

---


## Architecture

```
Client
  │
  ▼
FastAPI (app/main.py)
  │
  ├── /health  ──────────────────────────► HealthResponse
  │
  └── POST /api/v1/match
        │
        ├── Validate file type & size
        ├── save_upload() ──────────────► uploads/{resumes,jobs}/
        ├── extract_text() ─────────────► pdfminer / python-docx
        │
        └── MatchingEngine.run()
              │
              ├── nlp_service.preprocess()
              │     └── clean → spaCy tokenise → remove stops → lemmatise
              │
              ├── vectorizer_service.compute_similarity()
              │     └── TfidfVectorizer → cosine_similarity
              │
              ├── skill_matcher.compute_skill_match()
              │     └── taxonomy lookup → matching / missing
              │
              └── skill_matcher.generate_suggestions()
                    │
                    └── log_prediction() ──► logs/predictions.jsonl
                          │
                          └── MatchResponse ──► Client
```

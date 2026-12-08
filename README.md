
# MediPredict AI
### Intelligent Healthcare Analysis Platform

## 🌐 Live Demo

**Try MediPredict AI:** [Open Live Website](https://medipredict-frontend-4f87.onrender.com)

> Note: The free hosting service may take some time to wake up after inactivity. Use synthetic reports for testing.


## 1. Project Overview

MediPredict AI is an AI-powered healthcare analysis platform designed to extract laboratory parameters from medical reports, validate extracted values, and generate easy-to-understand explanations.

The platform combines OCR, rule-based validation, Retrieval-Augmented Generation (RAG), and AI-based explanations.

## 2. Key Features

- PDF and image-based medical report upload
- OCR-based text extraction
- Automated laboratory parameter extraction
- Reference-range-based validation
- Rule-based report interpretation
- AI-generated explanations using Groq
- Knowledge retrieval using Qdrant
- REST API using FastAPI
- Interactive dashboard using Streamlit
- PostgreSQL database integration
- Docker-based deployment

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.14 |
| Backend | FastAPI |
| Frontend | Streamlit |
| AI Integration | Groq |
| Vector Database | Qdrant |
| Embeddings | FastEmbed |
| Database | PostgreSQL |
| OCR | Tesseract |
| Containerization | Docker |

## 4. Project Structure

```text
MediPredict-AI/
├── data/
│   ├── raw/
│   ├── synthetic_reports/
│   └── processed/
├── frontend/
│   └── app.py
├── report_analyzer/
│   ├── api/
│   │   └── main.py
│   ├── database.py
│   ├── parameter_extractor.py
│   ├── medical_validator.py
│   ├── interpretation_engine.py
│   ├── groq_client.py
│   ├── qdrant_search.py
│   └── rag_interpreter.py
├── tests/
├── Dockerfile.backend
├── Dockerfile.frontend
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 5. Application URLs

When running locally:

- Frontend: http://localhost:8501
- Backend: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## 6. Installation and Setup

### Prerequisites

- Python 3.14
- PostgreSQL
- Docker Desktop (for Docker deployment)
- Groq API Key
- Qdrant Cloud account and API credentials
- Tesseract OCR

### Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd MediPredict-AI
```

### Create Virtual Environment

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Configure Environment Variables

Copy `.env.example` to `.env` and enter your own credentials.

Never commit `.env` to GitHub.

### Run the Backend

```bash
python -m uvicorn report_analyzer.api.main:app --reload
```

Backend: http://localhost:8000

### Run the Frontend

Open a separate terminal:

```bash
streamlit run frontend/app.py
```

Frontend: http://localhost:8501

### Docker Deployment

Build backend:

```bash
docker build -f Dockerfile.backend -t medipredict-backend .
```

Build frontend:

```bash
docker build -f Dockerfile.frontend -t medipredict-frontend .
```

For complete Docker networking and database configuration, refer to the project setup instructions.

## 7. Testing Results

- Synthetic dataset validation: 60/60 reports passed
- Parameter extraction: 1,050/1,050 fields matched against synthetic ground truth
- Automated tests: 33 passed, 1 skipped
- Docker backend and frontend: Successfully tested
- PostgreSQL connectivity: Successfully tested
- AI explanation generation: Successfully tested

These results represent software testing on synthetic data, not clinical validation.

## 8. Medical Safety Disclaimer

MediPredict AI is an educational and informational software project.

- It does not provide medical diagnoses.
- An abnormal laboratory result alone does not establish a diagnosis.
- Reference intervals are taken from the uploaded report.
- AI explanations are not a substitute for professional medical advice.
- Synthetic reference intervals are for software testing only.
- AI safety screening is a basic software check, not clinical certification.

## 9. Project Status

- Dataset generation: Completed
- OCR and extraction: Completed
- Parameter validation: Completed
- Rule-based interpretation: Completed
- Groq and Qdrant integration: Completed
- FastAPI backend: Completed
- Streamlit frontend: Completed
- PostgreSQL integration: Completed
- Integration testing: Completed
- Docker deployment: Completed
- Documentation: In progress


## 🌐 Live Demo

[Open MediPredict AI](https://medipredict-frontend-4f87.onrender.com)
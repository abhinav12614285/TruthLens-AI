# TruthLens AI
### Fake News and Misinformation Detector

TruthLens AI is an intelligent misinformation detection system designed to analyse news articles, claims, and URLs.

The system combines machine learning-based writing style analysis with evidence-based fact-checking to provide users with an informative assessment.

## Project Objectives

- Analyse news content and identify suspicious writing patterns.
- Detect potentially misleading or unreliable claims.
- Retrieve supporting or contradicting evidence.
- Present understandable results through a user-friendly interface.
- Maintain transparent verdicts and communicate uncertainty.

## Team Responsibilities

| Member | Role | Responsibility |
|---|---|---|
| Member 1 | Data and Testing Lead | Dataset collection, cleaning, preprocessing, evaluation and testing |
| Member 2 | ML Model Lead | Model development, training, prediction and model evaluation |
| Member 3 | Fact-Checking Lead | Claim extraction, evidence retrieval and verification |
| Member 4 | App Development and Integration Lead | Streamlit application, API, integration and user interface |

## Project Structure

```text
TruthLens-AI/
├── member1_data_testing/
├── member2_ml_model/
├── member3_fact_check/
├── member4_app_integration/
├── tests/
├── requirements.txt
├── .gitignore
└── README.md
```

## Technology Stack

- Python 3.13
- Streamlit
- FastAPI
- Pandas
- Scikit-learn
- Requests
- BeautifulSoup
- Trafilatura
- Pytest

## Important Design Principle

A suspicious writing style does not automatically mean that a claim is false.

The application will distinguish between:
- Machine learning-based style assessment
- Evidence-based fact-checking
- Final combined assessment

The system must communicate uncertainty whenever sufficient evidence is unavailable.

## Installation

Clone the repository:

```bash
git clone https://github.com/abhinav12614285/TruthLens-AI.git
cd TruthLens-AI
```

Create and activate a virtual environment:

```bash
py -3.13 -m venv .venv
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Project Status

Currently under development.
# TruthLens AI – Integration Contract

## 1. Purpose

This document defines the common input and output formats used by all project modules.

## 2. Input Format

The application accepts either text or a URL.

```json
{
  "text": "News claim or article text",
  "url": null
}
```

At least one of text or URL should be provided.

## 3. Member 1 – Data and Testing

Responsibilities:
- Dataset collection and cleaning
- Duplicate removal
- Data preprocessing
- Train, validation and test splitting
- Evaluation metrics
- Error logging

Dataset fields:

| Field | Description |
|---|---|
| text | News article or claim |
| label | fake or real |
| source | Dataset source, if available |

## 4. Member 2 – Machine Learning

Responsibilities:
- Model training
- Model evaluation
- Prediction

Expected prediction output:

```json
{
  "style_label": "suspicious",
  "fake_probability": 0.78
}
```

Important: fake_probability represents the model's learned style-classification score. It is NOT the probability that the claim is factually false.

## 5. Member 3 – Fact Checking

Responsibilities:
- Extract claims
- Search for relevant evidence
- Identify supporting or contradicting evidence

Expected output:

```json
{
  "status": "unverified",
  "evidence": [],
  "sources": []
}
```

Allowed statuses:
- supported
- contradicted
- unverified

## 6. Member 4 – Application and Integration

Responsibilities:
- Streamlit landing page
- User dashboard
- Input validation
- Integration of ML and fact-checking modules
- Final result presentation
- API development

## 7. Combined Result

The application should return:

```json
{
  "verdict": "unverified",
  "style_assessment": {
    "label": "suspicious",
    "fake_probability": 0.78
  },
  "fact_check": {
    "status": "unverified",
    "evidence": [],
    "sources": []
  },
  "explanation": "Insufficient evidence to determine the factual accuracy."
}
```

## 8. Integration Rules

1. Every module must return the agreed output format.
2. Missing evidence must not be treated as proof of falsehood.
3. Suspicious writing style must not independently determine the final verdict.
4. All modules must handle errors gracefully.
5. Source URLs and evidence must be preserved wherever available.
6.
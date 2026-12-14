# Shared task board

Roles follow the blueprint. This repository implements **Member 1 (data + testing)** and **Member 4 (app + integration)** fully, and ships working **predict()** / **check()** contracts so M2 and M3 can swap in stronger models later.

| ID | Owner | Stage | Deliverable | Status |
| --- | --- | --- | --- | --- |
| M1.1 | Member 1 | Days 1–3 | Licence notes, label map, clean + 70/15/15 splits | Done in-repo |
| M1.2 | Member 1 | Days 4–7 | Fresh recent-claims set kept out of training | `member1_data_testing/data/fresh_test/recent_claims.csv` |
| M1.3 | Member 1 | Days 8–11 | Evaluation script (accuracy, precision, recall, F1, matrix, errors) | `member1_data_testing/scripts/evaluate.py` |
| M2.1 | Member 2 | Days 1–3 | Colab / sample `predict()` run | `member2_ml_model/notebooks/colab_sample.py` |
| M2.2 | Member 2 | Days 4–7 | TF-IDF + Logistic Regression | `member2_ml_model/src/ml/`, `member2_ml_model/models/` |
| M3.1 | Member 3 | Days 1–3 | Fact Check API key | `.env.example` |
| M3.2 | Member 3 | Days 4–7 | Claim extractor + `check()` | `member3_fact_check/src/factcheck/` |
| M4.1 | Member 4 | Days 1–3 | Repo folders, API format, Streamlit/FastAPI shell | this repo |
| M4.2 | Member 4 | Days 4–7 | URL extraction + results screen | `member3_fact_check/src/factcheck/extract.py`, `member4_app_integration/app/streamlit_app.py` |
| M4.3 | Member 4 | Days 8–11 | Integrate `predict()` + `check()` and verdict rules | `member4_app_integration/src/verdict.py`, `member4_app_integration/src/pipeline.py` |

## Agreed formats

**CSV:** `text`, `label` (1 = fake, 0 = real), `source`

**predict(text)** → `{ fake_probability, key_words }`

**check(text)** → `{ status: supported|contradicted|unverified, sources }`

**API** `POST /analyze` → `{ label, score, reasons, sources }`

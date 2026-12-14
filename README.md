# ClaimCheck — Fake News and Misinformation Detector

Paste an English article, short claim, or web link. The app runs two checks at once:

1. **Style Reader** — TF-IDF + logistic regression scores sensational writing and lists trigger words.
2. **Receipt Checker** — extracts the main claim and queries the Google Fact Check Tools API.

Those results are combined with an honesty rule: if solid evidence is missing, the verdict is **Unverified** (with an extra warning only when the style score is high). The app does not guess Real or Fake.

```
Input (text / URL) → clean text → Style check + Fact check → combined verdict
```

This repository is the 2-week end-to-end prototype. **Member 1** (data + testing) and **Member 4** (app + integration) are implemented here, using the agreed contracts for **Member 2** (`predict`) and **Member 3** (`check`).

## Verdict rules (Member 4)

| Evidence found | Verdict shown |
| --- | --- |
| Contradicted by sources | Likely false, with clickable sources |
| Supported by sources | Likely true, with clickable sources |
| Unverified + AI score ≥ 0.7 | Unverified: writing style looks suspicious |
| Unverified + AI score < 0.7 | Unverified |

## Quick start

```powershell
cd "C:\Projects\Fake News AI"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Add a Google Fact Check Tools API key to `.env` as `GOOGLE_FACT_CHECK_API_KEY` if you have one. Without a key, the receipt checker returns **Unverified** instead of inventing sources.

If `pandas` / `scikit-learn` wheels cannot load on a locked-down Windows machine, the same scripts train a pure-Python TF-IDF + logistic regression model instead. Prefer scikit-learn when it imports cleanly (Colab or a normal Python install).

Prepare data, train the style model, and print metrics:

```powershell
python member1_data_testing/scripts/prepare_data.py
python member2_ml_model/scripts/train_model.py
python member1_data_testing/scripts/evaluate.py
```

Run the API and the app (two terminals):

```powershell
uvicorn member4_app_integration.src.api.main:app --reload --port 8000
streamlit run member4_app_integration/app/streamlit_app.py
```

Open the Streamlit URL printed in the terminal. FastAPI docs: http://127.0.0.1:8000/docs

### API

`POST /analyze`

```json
{ "text": "Your claim or article", "url": "https://optional.news/story" }
```

```json
{
  "label": "Unverified",
  "score": 0.42,
  "reasons": ["..."],
  "sources": [{ "title": "...", "url": "...", "publisher": "...", "rating": "..." }]
}
```

## Project layout

| Path | Owner | Role |
| --- | --- | --- |
| `member1_data_testing/` | M1 | Data splits, fresh test claims, outputs, preparation and evaluation scripts |
| `member2_ml_model/` | M2 | Colab notebook, saved models, training script and model tests |
| `member3_fact_check/` | M3 | Fact-check module and claim extraction |
| `member4_app_integration/` | M4 | Streamlit screen and app integration tests |
| `member2_ml_model/src/ml/` | M2 contract | `predict(text)` |
| `member3_fact_check/src/factcheck/` | M3 contract | Claim extractor + `check(text)` |
| `member3_fact_check/src/factcheck/extract.py` | M4 | URL article extraction |
| `member4_app_integration/src/verdict.py` | M4 | Honest combination rules |
| `member4_app_integration/src/api/main.py` | M4 | FastAPI |
| `member4_app_integration/app/streamlit_app.py` | M4 | Results screen for non-technical users |

Drop WELFake, ISOT (`True.csv` / `Fake.csv`), LIAR TSV, or IFND files into `member1_data_testing/data/raw/` and re-run `member1_data_testing/scripts/prepare_data.py`. Label mapping notes: `member1_data_testing/data/notes/licenses.md`.

Publisher giveaways such as “Reuters” and “PTI” are stripped so the style model cannot cheat by memorising agency names.

## Team (2-week stages)

- **Days 1–3** — datasets, formats, API shell  
- **Days 4–7** — style model, fact-check API, URL extraction, results UI  
- **Days 8–11** — integrate `predict()` + `check()`, evaluation script  
- **Days 12–14** — fixes, outside-user pass, freeze, demo  

See `TASKS.md` for the board.

## Tests

```powershell
python -m pytest tests -q
```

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
python scripts/prepare_data.py
python scripts/train_model.py
python scripts/evaluate.py
```

Run the API and the app (two terminals):

```powershell
uvicorn src.api.main:app --reload --port 8000
streamlit run app/streamlit_app.py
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
| `data/` | M1 | Raw dumps, processed 70/15/15 splits, fresh test claims |
| `scripts/prepare_data.py` | M1 | Clean, strip publisher clues, split, overlap check |
| `scripts/evaluate.py` | M1 | Accuracy, precision, recall, F1, confusion matrix, error logs |
| `src/ml/` | M2 contract | `predict(text)` |
| `src/factcheck/` | M3 contract | Claim extractor + `check(text)` |
| `src/factcheck/extract.py` | M4 | URL article extraction |
| `src/verdict.py` | M4 | Honest combination rules |
| `src/api/main.py` | M4 | FastAPI |
| `app/streamlit_app.py` | M4 | Results screen for non-technical users |

Drop WELFake, ISOT (`True.csv` / `Fake.csv`), LIAR TSV, or IFND files into `data/raw/` and re-run `scripts/prepare_data.py`. Label mapping notes: `data/notes/licenses.md`.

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

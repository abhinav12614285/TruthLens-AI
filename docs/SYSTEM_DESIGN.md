# System design

## Architecture

Streamlit accepts article text or a URL and submits it to FastAPI. The API
extracts article text for URL submissions, then calls the style classifier
and fact-checker when available. The verdict combiner uses evidence status
to produce a factual verdict and presents the style score separately.

The API reports accepted input when both modules are absent. If one module
fails or is absent, it reports a partial result. The dashboard marks partial
results for the user. A completed response requires both modules to return
results. The integration contract describes the shared formats.

## Running locally

Install dependencies with `python -m pip install -r requirements.txt`.
From the repository root, run `python -m member4_app_integration.run_app`.
Open the Streamlit address printed in the terminal. The launcher starts the
API on port 8000 and the UI on port 8501 by default. Set PORT to change the
UI port.

## Container deployment

Build with `docker build -t truthlens-ai .` and run with
`docker run --rm -p 8501:8501 truthlens-ai`. The container starts both
processes. Hosting providers can set PORT to their assigned UI port.
The image does not include the local training CSVs. Supply the trained model
artifacts and any fact-checker configuration required by Members 2 and 3
before deploying a complete system.

## Acceptance checklist

- Verify /health reports both modules available.
- Submit text and a working article URL through the dashboard.
- Check supported, contradicted and unverified outcomes against real evidence.
- Confirm partial responses are visibly labeled.
- Complete the five-user feedback exercise and record fixes.
- Deploy to the chosen host and record the live URL and a backup demo video.

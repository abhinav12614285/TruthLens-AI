# Starts Streamlit from the project root.
Set-Location $PSScriptRoot
if (Test-Path .\.venv\Scripts\Activate.ps1) {
    .\.venv\Scripts\Activate.ps1
}
streamlit run app/streamlit_app.py

# Starts Streamlit from the project root.
Set-Location $PSScriptRoot
if (Test-Path .\.venv\Scripts\Activate.ps1) {
    .\.venv\Scripts\Activate.ps1
}
streamlit run member4_app_integration/app/streamlit_app.py

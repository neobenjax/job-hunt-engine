# Quickstart: Control Center

## Prerequisites
Ensure all Python dependencies are installed, including Streamlit:
```bash
pip install -r requirements.txt
# Ensure streamlit is in requirements.txt
```

## Running the UI

1. Start the Streamlit application from the project root:
```bash
streamlit run src/ui/control_center.py
```

2. The application will launch a local web server (typically on `http://localhost:8501`) and open in your default browser.

3. From the UI, you can:
   - Append valid HTTP/HTTPS URLs to the intercept queue.
   - Run the Orchestrator daemon (`python src/core/orchestrator.py --force-run`).
   - Edit the sandbox workspace text and run the Sandbox Harness (`python src/cli/sandbox_harness.py`).
   - View real-time terminal output directly in the browser.

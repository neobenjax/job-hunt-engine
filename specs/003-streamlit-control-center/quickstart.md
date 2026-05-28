# Quickstart: Control Center

## Prerequisites
Ensure all Python dependencies are installed:
```bash
pip install -r requirements.txt
```

## Running the UI

1. Start the Streamlit application from the project root:
```bash
streamlit run src/ui/control_center.py
```

2. The application will launch a local web server (typically on `http://localhost:8501`) and automatically open in your default web browser.

3. From the UI, you can:
   - **Intercept Manager Mode**:
     - Append multiple job posting URLs at once using the bulk text area.
     - Validate input URLs protocol (HTTP/HTTPS) automatically.
     - Clear or append directly to `data/intercept.txt` and inspect current queue contents.
     - Trigger the active Orchestrator daemon (`python src/core/orchestrator.py --force-run`) with non-blocking subprocess priority adjustments.
     - Stream execution logs in real-time.
   - **Sandbox Playground Mode**:
     - Write/edit raw job descriptions in the Workspace editor (automatically synced bi-directionally with `data/sandbox/scratch_job.txt`).
     - Configure tailoring parameters (Document Type: `resume` or `cover_letter`, and local Ollama model choice e.g., `llama3`).
     - Trigger Ollama tailoring via `python src/cli/sandbox_harness.py`.
     - Stream background execution logs and read the output in a markdown-rendered or raw toggle panel.
     - Reset the playground (wipes workspace scratch text, output markdown, session logs, and resets files).


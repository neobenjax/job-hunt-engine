# Daily Use Guide: Job-Hunt Engine

This guide details how to configure, run, and manage your Job-Hunt Engine on a day-to-day basis.

---

## 1. Quick Config Reference

To tailor the engine to your profile and criteria, modify the following files in the `config/` directory:

### Personal Profile (`config/master_profile.json`)
* **Purpose**: This is the absolute truth about your career history, education, skills, and metrics.
* **Important**: The AI tailoring engine will strictly use ONLY this information to write resumes and cover letters to prevent hallucinating fake experience.
* **How to update**: Edit contact info, technical skills list, and add your new job descriptions under `professional_experience`.

### Search Preferences (`config/search_criteria.json`)
* **Purpose**: Determines which jobs are skipped or tailored.
* **Parameters**:
  - `target_titles`: List of titles to match (e.g. `["Front End Developer"]`). The engine checks if the job title contains one of these (case-insensitive).
  - `min_salary`: Numeric floor (e.g., `85000`). If a job lists a salary below this, it is skipped.
  - `allowed_locations`: Location tags allowed (e.g., `["Remote", "Hybrid"]`).
  - `scan_urls`: The URLs of the job boards or RSS feeds to scrape during the automated daily scan.

### Writing Style Guide (`config/writing_style_guide.md`)
* **Purpose**: Directs the voice, tone, and markdown layout constraints (e.g., keeping resumes strictly in Markdown format, using bullet points, and personal pronouns).

---

## 2. Daily Commands

Make sure to activate your virtual environment in PowerShell first:
```powershell
.\venv\Scripts\Activate.ps1
```

### Triggering Manual Job Interceptions
If you find a job listing online, simply paste the URL into:
```text
data/intercept.txt
```
*The engine will claim it instantly during its next execution cycle, display a Windows Toast Notification, wipe the file, and begin tailoring.*

### Running the Engine (Testing Mode)
Runs a dry-run using mock APIs and saves mock tailored assets to `data/mock_drive/Job_Applications/YYYY-MM-DD/` and logs to `data/digest_email_debug.html`:
```powershell
python src/core/orchestrator.py --dry-run
```

### Running the Engine (Production Active Mode)
Triggers a live run immediately (crawls job sites, tailors documents, uploads to Drive, sends Gmail digest):
```powershell
python src/core/orchestrator.py --force-run
```

### Managing Job Statuses (CRM CLI)
Exposes an interactive interface to transition job states:
```powershell
python src/cli/crm.py --update
```
- Type `<id> applied` to mark an application as submitted.
- Type `<id> archived` to archive a role you no longer wish to track.
- Type `q` to exit.

---

## 3. How to Start / Stop the Background Daemon

### Automatic Daily Run (Windows Startup)
The engine has built-in **Catch-Up Execution** logic. If the scheduler missed a run because the machine was powered down, it executes the morning digest immediately upon the first startup.

To configure the daemon to launch silently in the background on system boot:
1. Open the Windows Run dialog (`Win + R`), type `shell:startup`, and press Enter. This opens your Startup folder.
2. Right-click inside the folder, select **New** -> **Shortcut**.
3. In the path field, enter:
   ```cmd
   cmd.exe /c "cd /d D:\AI\Vibe Coding\job-hunt-engine && .\venv\Scripts\python.exe src/core/orchestrator.py"
   ```
4. Name the shortcut (e.g. `Job Hunt Engine`).
5. Right-click the newly created shortcut, select **Properties**, change the **Run** dropdown option to **Minimised** (this ensures it runs quietly in the background without popping up terminal windows on boot).

### Stopping the Daemon
- If the script is running in an active terminal window, press `Ctrl + C` (KeyboardInterrupt).
- If the script is running silently in the background, you can terminate the python process via task manager or PowerShell:
  ```powershell
  Stop-Process -Name "python"
  ```

---

## 4. Streamlit Control Center UI (Recommended)

For a premium, browser-based graphical interface to manage your daily workflow without using the command line:

### Running the Control Center
Activate your virtual environment and start the Streamlit application:
```powershell
python -m streamlit run src/ui/control_center.py --browser.gatherUsageStats false
```
The application will launch on `http://localhost:8501` and automatically open in your default browser.

### Key UI Features
* **Intercept Manager**: Add job URLs (validated automatically) to `data/intercept.txt` and trigger the Core Orchestrator daemon in a non-blocking background process with real-time log streaming.
* **Sandbox Playground**: Bi-directional editor synced with `data/sandbox/scratch_job.txt` to test document generation (`src/cli/sandbox_harness.py`) with customizable Ollama models. Supports visual rendering toggles for the generated output document.


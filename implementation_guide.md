# Job-Hunt Engine Implementation & Setup Guide

This guide provides detailed instructions on how to install dependencies, obtain credentials, and configure the Job-Hunt Engine to run in production mode.

---

## 1. Firecrawl Ingestion Setup

The system uses **Firecrawl** to scrape job postings and extract clean, structured JSON data.

### How to get the API Key:
1. Go to [Firecrawl.dev](https://firecrawl.dev) and sign up for an account.
2. Navigate to your dashboard and copy your API Key.
3. Open the `.env` file in the root directory of this project.
4. Replace `YOUR_FIRECRAWL_API_KEY_HERE` with your actual key:
   ```env
   FIRECRAWL_API_KEY=fc-xxxx...
   ```

---

## 2. Google Drive & Gmail OAuth2 Credentials

The system integrates with **Google Drive** (to upload tailored resumes/cover letters) and **Gmail** (to send your morning email digest).

### Setup Google Cloud Project:
1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project (e.g., `Job Hunt Engine`).
3. Enable the following APIs:
   - **Google Drive API**
   - **Gmail API**
4. Configure the **OAuth Consent Screen**:
   - Select **External** user type.
   - Set the publishing status to **Testing**.
   - Add your Gmail address as a **Test User** (required while the app is in testing mode).
   - Add the scopes:
     - `https://www.googleapis.com/auth/drive.file`
     - `https://www.googleapis.com/auth/gmail.send`
5. Generate Credentials:
   - Go to the **Credentials** page.
   - Click **Create Credentials** -> **OAuth client ID**.
   - Select **Desktop App** as the Application type.
   - Click **Create** and download the credentials JSON file.
6. Place the File:
   - Rename the downloaded file to `credentials.json`.
   - Place it inside the `config/` directory (replacing or copying from `config/credentials.json.placeholder`):
     ```text
     config/credentials.json
     ```

### First-Time Authentication:
- When you run the engine for the first time without a saved token:
  ```powershell
  .\venv\Scripts\python.exe src/core/orchestrator.py --force-run
  ```
- A browser window will open asking you to log in to your Google Account.
- Grant permissions. The app will automatically save your access token as `config/token.json`.
- Subsequent runs will execute completely headlessly using this token and refresh it in the background.

---

## 3. Local AI Tailoring (Ollama)

All document tailoring runs locally on your computer to ensure absolute privacy of your PII (Personal Identifiable Information).

### Setup Ollama:
1. Download and install Ollama from [Ollama.com](https://ollama.com).
2. Open your terminal/PowerShell and run the following command to download the `llama3` model:
   ```powershell
   ollama pull llama3
   ```
3. Ensure Ollama is running in the background (you should see the Ollama icon in the Windows taskbar tray).
4. The system automatically handles connecting to Ollama at `http://localhost:11434` and restricts hardware thread utilization to `50%` of your available cores at a lowered process priority to prevent your computer from freezing.

---

## 4. Run Execution Commands

### Run Dry-Run (Safe Testing Mode)
Runs the entire pipeline using mock/local fallbacks for Firecrawl, Google Drive, and email, verifying your local Ollama connection:
```powershell
.\venv\Scripts\python.exe src/core/orchestrator.py --dry-run
```

### Run Active Pipeline (Production Mode)
Runs the pipeline actively, calling Firecrawl, Google Drive, and Gmail APIs:
```powershell
.\venv\Scripts\python.exe src/core/orchestrator.py --force-run
```

### CLI CRM Mode
List tailored applications, mark jobs as `Applied` or `Archived`:
```powershell
.\venv\Scripts\python.exe src/cli/crm.py --update
```

### Automated Unit Tests
To run the automated tests suite:
```powershell
.\venv\Scripts\pytest
```

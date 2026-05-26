# Quickstart Guide

## Prerequisites
- Windows OS (target environment)
- Python 3.11+
- Ollama installed locally and running
- Firecrawl API key
- Google Cloud Console Project (OAuth2 Desktop App credentials)

## Setup Instructions

1. **Clone and Install**
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Configuration**
   Ensure the following configuration assets exist and are valid:
   - `config/master_profile.json` (Your personal background/work details)
   - `config/writing_style_guide.md` (Formatting and tone anchor)
   - `config/summary_benchmarks.md` (Personal summary few-shot templates)
   - `config/search_criteria.json` (Your target job titles, salary floor, location type preferences, and search URLs)
   
   Configure API Credentials:
   - Create a `.env` file in the project root containing your Firecrawl API Key:
     ```env
     FIRECRAWL_API_KEY=your_key_here
     ```
   - Download your Desktop Application client secrets from Google Cloud Console, rename the file to `credentials.json`, and place it in the `config/` directory:
     ```text
     config/credentials.json
     ```
   - Pull the required local LLM in Ollama:
     ```bash
     ollama pull llama3
     ```

3. **Initialize Database**
   ```bash
   .\venv\Scripts\python.exe src/core/database.py --init
   ```

4. **Run Daemon in Dry-Run Mode (Testing/Mock Mode)**
   Verifies asset validation, criteria matching, local Ollama tailoring, and generates HTML logs locally without external API requirements:
   ```bash
   .\venv\Scripts\python.exe src/core/orchestrator.py --dry-run
   ```

5. **Run Daemon in Production Mode**
   Performs live Firecrawl scans, local tailoring, Google Drive uploads, and dispatches the Gmail daily digest email:
   ```bash
   .\venv\Scripts\python.exe src/core/orchestrator.py --force-run
   ```

6. **CLI CRM Mode**
   Exposes interactive interface to transition job states ('Tailored' -> 'Applied' / 'Archived'):
   ```bash
   .\venv\Scripts\python.exe src/cli/crm.py --update
   ```


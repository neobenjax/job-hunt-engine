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
   Ensure `config/master_profile.json`, `config/writing_style_guide.md`, and `config/summary_benchmarks.md` exist and are valid.

3. **Initialize Database**
   ```bash
   python src/core/database.py --init
   ```

4. **Run Daemon (Interactive/Testing)**
   ```bash
   python src/core/orchestrator.py --force-run
   ```

5. **CLI CRM Mode**
   ```bash
   python src/cli/crm.py --update
   ```

# Job-Hunt Engine

A local-first, single-tenant automated job discovery and application tailoring daemon designed to run locally on Windows. It crawls job postings, evaluates them against specific criteria, and uses local AI inference to generate personalized application assets—ensuring your personal data (PII) never leaks to the cloud.

---

## Key Features
- **Local-First & Privacy Isolated**: All sensitiveWork History data and generated documents are stored and processed locally. No PII is sent to external LLMs.
- **PowerShell Windows Toast Alerts**: Integrates native, non-blocking toast notifications on Windows startup or intercept events without broken dependencies.
- **Structured Data Extraction**: Leverages Firecrawl's Cloud API to extract raw job posts into clean, validated JSON.
- **Deduplication Engine**: Enforces a unique SHA256 natural key composite (`company` + `title`) in SQLite to ensure you never process the same role twice.
- **Go/No-Go Gateway**: Matches salary, location types (Remote, Hybrid, On-site), and titles from your criteria before processing.
- **Personalized Local AI Tailoring**: Restricts local Ollama inference (`llama3` model) to low OS process priority and 50% CPU thread cap to maintain workstation fluidity while generating resumes/cover letters.
- **Google Cloud Suite Integration**: Sequentially uploads generated assets to structured nested Google Drive directories and dispatches a high-contrast theme-resilient HTML daily digest email.
- **Catch-Up Run Daemon**: Automatically runs upon login if a scheduled daily run window was missed.

---

## Directory Structure
```text
job-hunt-engine/
├── config/
│   ├── master_profile.json          # Your authentic career details
│   ├── writing_style_guide.md       # Tone and formatting parameters
│   ├── summary_benchmarks.md        # AI professional summary templates
│   ├── search_criteria.json         # Scan URLs and gateway preferences
│   └── credentials.json.placeholder  # Template client secrets
├── src/
│   ├── core/
│   │   ├── config.py                # Fail-fast configurations validator
│   │   ├── database.py              # SQLite database and gateway filtering
│   │   └── orchestrator.py          # Daemon pipeline loop and intercept watch
│   ├── ingestion/
│   │   └── firecrawl_client.py      # Firecrawl structured extractor
│   ├── tailoring/
│   │   └── ollama_client.py         # Capped local AI inference
│   ├── sync/
│   │   └── drive_client.py          # Google Drive sync & Gmail digest client
│   └── cli/
│       └── crm.py                   # State transition CLI manager
├── tests/                           # Pytest automated test suites
├── implementation_guide.md          # Setup and credentials guide
└── DAILY_USE.md                     # Commands and configuration guide
```

---

## Installation & Setup

Please refer to **[implementation_guide.md](implementation_guide.md)** for a detailed walkthrough on setting up your Google Cloud OAuth2 credentials, configuring the Firecrawl API key, installing local Ollama, and initializing the database.

## Daily Operation

Please refer to **[DAILY_USE.md](DAILY_USE.md)** for commands on running the daemon, starting/stopping tasks, and editing configurations.

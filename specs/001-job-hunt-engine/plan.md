# Implementation Plan: Job-Hunt Engine

**Branch**: `001-job-hunt-engine` | **Date**: 2026-05-19 | **Spec**: [specs/001-job-hunt-engine/spec.md](specs/001-job-hunt-engine/spec.md)

**Input**: Feature specification from `/specs/001-job-hunt-engine/spec.md`

## Summary

Build a local-first, single-tenant automated job discovery and application tailoring daemon. The system will leverage Firecrawl for external job scraping, SQLite for strict deduplication, and a local Ollama LLM to generate highly personalized resumes and cover letters using a file-based master profile, strictly preventing PII from leaking to the cloud.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: `ollama-python`, `firecrawl-py`, `google-api-python-client`, `schedule` (or native Windows Task Scheduler)

**Storage**: SQLite (required per constitution, with 5000ms busy timeout)

**Data Ingestion**: Firecrawl Cloud API (structured JSON extraction)

**Testing**: `pytest`

**Target Platform**: Windows Desktop (Background Daemon & CLI)

**Project Type**: Background Daemon / CLI CRM Tool

**Performance Goals**: 50% max hardware thread utilization, 2-second API batching

**Constraints**: Absolute PII isolation, headless OAuth2, network-latency resilient

**Scale/Scope**: Single-tenant personal career management

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **Data Privacy & Isolation**: All sensitive data and generated assets remain strictly local. No PII is sent to cloud LLMs.
- [x] **Pragmatic Hybrid Computing**: Storage is SQLite. Ingestion is Firecrawl. Inference is local Ollama.
- [x] **Cost-Controlled Operation**: Local inference eliminates token costs.
- [x] **Multi-Platform Deduplication**: Enforced via SHA256(Lower(Company) + Lower(Job Title)) composite key.
- [x] **Station Responsiveness**: Background threads capped at 50% capacity; Ollama runs at low OS priority.
- [x] **Single-Tenant Desktop Boundary**: Architecture explicitly locks out multi-tenant web databases.

## Project Structure

### Documentation (this feature)

```text
specs/001-job-hunt-engine/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (OAuth2, JSON schemas)
└── tasks.md             # Phase 2 output (future)
```

### Source Code (repository root)

```text
src/
├── core/
│   ├── orchestrator.py    # Master daemon loop and network ping
│   ├── config.py          # Reference asset validators
│   └── database.py        # SQLite engine & deduplication logic
├── ingestion/
│   └── firecrawl_client.py# API extraction and rate-limit backoff
├── tailoring/
│   └── ollama_client.py   # Local inference, thread capping
├── sync/
│   └── drive_client.py    # Headless OAuth2 and batched delivery
└── cli/
    └── crm.py             # --update Interactive CLI interface

tests/
├── integration/
└── unit/
```

**Structure Decision**: A modular Python background service with an attached CLI. Separation of concerns between `ingestion` (cloud scraping), `tailoring` (local AI), and `sync` (Google Drive) ensures adherence to the Constitution's data boundaries.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

*No violations detected. Strict adherence achieved.*

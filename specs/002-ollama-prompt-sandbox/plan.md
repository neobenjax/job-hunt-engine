# Implementation Plan: Ollama Prompt Sandbox Harness

**Branch**: `002-ollama-prompt-sandbox` | **Date**: 2026-05-26 | **Spec**: [specs/002-ollama-prompt-sandbox/spec.md](specs/002-ollama-prompt-sandbox/spec.md)

**Input**: Feature specification from `/specs/002-ollama-prompt-sandbox/spec.md`

## Summary

Build a standalone, local CLI sandbox harness (`src/cli/sandbox_harness.py`) to execute Ollama prompt engineering iterations. The harness bypasses the external scraping ingestion and SQLite tracking database entirely. It loads verified local master profile information and reference markdown files, reads a raw job description from `data/sandbox/scratch_job.txt`, and generates a streaming tailored resume or cover letter. The harness uses the exact same prompt configuration logic as the production pipeline by extracting prompt assembly helpers from `src/tailoring/ollama_client.py`. CPU threads are capped at 50% capacity, OS process priority is set to below-normal (or nice 10), and native Windows toast alerts are shown on launch failures via background PowerShell subprocesses.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: `ollama` (local python bindings), `psutil` (for process priority management)

**Storage**: None (explicitly bypassed; database writes or reads are not permitted)

**Data Ingestion**: Plain text files (`data/sandbox/scratch_job.txt`)

**Testing**: `pytest`

**Target Platform**: Windows Desktop (with POSIX nice fallback for cross-platform execution support)

**Project Type**: CLI / Standalone Developer Tool

**Performance Goals**: Start streaming LLM tokens to standard output in under 3 seconds (excluding model loading/warmup)

**Constraints**: Absolute database isolation (no writes to `job_hunt.db`), 50% CPU logical core capping, below-normal process class priority

**Scale/Scope**: Single-tenant developer prompt harness

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **Data Privacy & Isolation**: All sensitive profile data and generated cover letters/resumes are kept strictly on the local machine. No cloud API or LLM endpoint is called.
- [x] **Pragmatic Hybrid Computing**: Inference runs locally on Ollama nodes. Ingestion is bypassed.
- [x] **Cost-Controlled Operation**: No cloud costs or token consumption occurs.
- [x] **Multi-Platform Deduplication**: Bypassed for testing purposes; no db writes.
- [x] **Station Responsiveness**: Enforces thread capping options in the Ollama client and nice/priority adjustments on Windows/Linux via `psutil`.

## Project Structure

### Documentation (this feature)

```text
specs/002-ollama-prompt-sandbox/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   └── cli-schema.md    # Interface schema
└── checklists/
    └── requirements.md  # Specification checklist
```

### Source Code (repository root)

```text
src/
├── core/
│   └── orchestrator.py    # show_toast helper imported from here
├── tailoring/
│   └── ollama_client.py   # Refactored to separate prompt assembly from client.chat call
└── cli/
    └── sandbox_harness.py # Standalone sandbox script

data/
└── sandbox/
    ├── scratch_job.txt    # Default job scratch file
    └── sandbox_output.md  # Default generated markdown output
```

**Structure Decision**: A standalone executable script placed under `src/cli/` to keep developer tooling separate from core source files. Relies on a small, non-breaking extraction of prompt-building functions inside `src/tailoring/ollama_client.py` to ensure zero prompt drift.

## Complexity Tracking

*No violations detected. Zero database dependencies and complete separation of concerns.*

# Implementation Plan: Streamlit Control Center

**Branch**: `003-streamlit-control-center` | **Date**: 2026-05-28 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/003-streamlit-control-center/spec.md`

## Summary

Deliver a lean, Python-native Streamlit graphical interface to manage local automation files (`data/intercept.txt`, `data/sandbox/scratch_job.txt`) and execute core daemon scripts (`src/core/orchestrator.py`, `src/cli/sandbox_harness.py`) via non-blocking subprocesses, replacing terminal interactions.

## Technical Context

**Language/Version**: Python 3.11

**Primary Dependencies**: Streamlit, `subprocess`, `os`

**Storage**: Local Filesystem (intercept queue, sandbox workspace files)

**Data Ingestion**: N/A

**Testing**: `pytest`

**Target Platform**: Local Workstation (Windows Desktop)

**Project Type**: Desktop Web UI Wrapper

**Performance Goals**: UI remains highly responsive during long-running background script execution.

**Constraints**: Run locally out-of-the-box, no heavy JS frontend dependencies, must not lock up Streamlit threads.

**Scale/Scope**: Developer tool, single user, managing text files and orchestrator execution.

## Constitution Check

*GATE: Passed.*

- **Data Privacy & Isolation**: Compliant. UI manages local files and processes, keeping data on-device.
- **Pragmatic Hybrid Computing**: Compliant. Streamlit runs locally without adding third-party dependencies for UI hosting.
- **Cost-Controlled Operation**: Compliant.
- **Multi-Platform Deduplication**: N/A for UI.
- **Station Responsiveness**: Compliant. Non-blocking `subprocess.Popen` utilized so UI doesn't freeze the host or lock up resources.

## Project Structure

### Documentation (this feature)

```text
specs/003-streamlit-control-center/
├── plan.md              # This file
├── research.md          # Research and architectural decisions
├── data-model.md        # File schemas and state management
├── quickstart.md        # Run instructions
└── tasks.md             # Tasks (to be generated)
```

### Source Code (repository root)

```text
src/
└── ui/
    └── control_center.py    # Main Streamlit application
```

**Structure Decision**: Added a `ui/` directory under `src/` to isolate Streamlit visual components from `core/` and `cli/` logic.

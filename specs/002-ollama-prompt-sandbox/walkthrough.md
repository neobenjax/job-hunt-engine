# Walkthrough: Ollama Prompt Sandbox Harness

This guide outlines the architectural modifications and provides manual verification steps to validate the sandbox harness execution.

## Changes Made

### 1. Refactored Prompt Compilation
- **File**: [ollama_client.py](file:///d:/AI/Vibe%20Coding/job-hunt-engine/src/tailoring/ollama_client.py)
- **Change**: Extracted the system prompt compilation and client options building from the synchronous inference function into a reusable helper function `prepare_tailoring_payload`.
- **Impact**: Both the production tailoring pipeline and the sandbox harness run the exact same prompt generation logic, eliminating any configuration or prompt drift.

### 2. Standalone Sandbox CLI Harness
- **File**: [sandbox_harness.py](file:///d:/AI/Vibe%20Coding/job-hunt-engine/src/cli/sandbox_harness.py)
- **Change**: Added a new CLI harness module.
- **Key Features**:
  - Exposes arguments for `--type` (resume/cover_letter), `--model`, `--input`, and `--output`.
  - Performs validation checks on local config assets and launches a Windows Balloon toast notification (via background PowerShell subprocess) on setup/validation failure.
  - Caps threads at 50% CPU logical core count.
  - Lowers process nice levels to `BELOW_NORMAL_PRIORITY_CLASS` on Windows (or 10 nice on POSIX) using `psutil`.
  - Bypasses the SQLite database completely to allow isolated testing.
  - Streams LLM token outputs to console and appends/flushes to output file concurrently in real-time.

### 3. Automated Test Suite
- **Files**:
  - [test_ollama_client_refactor.py](file:///d:/AI/Vibe%20Coding/job-hunt-engine/tests/test_ollama_client_refactor.py): Verifies prompt compiler returns correct prompt structure.
  - [test_sandbox_harness_us1.py](file:///d:/AI/Vibe%20Coding/job-hunt-engine/tests/test_sandbox_harness_us1.py): Verifies argument parsing, missing input checks, missing asset triggers, and successful mock stream writing.
  - [test_sandbox_resources.py](file:///d:/AI/Vibe%20Coding/job-hunt-engine/tests/test_sandbox_resources.py): Verifies process priority nice settings and logical thread limit caps.
  - [test_sandbox_streaming.py](file:///d:/AI/Vibe%20Coding/job-hunt-engine/tests/test_sandbox_streaming.py): Verifies stdout and file stream loops.

---

## Verification Plan

### Automated Test Verification
Run the pytest suite to verify all unit and integration tests:

```bash
venv\Scripts\pytest
```

All 16 tests should pass successfully.

### Manual Sandbox Verification

1. Write a job description to `data/sandbox/scratch_job.txt`:
   ```bash
   mkdir -p data/sandbox
   # Add job text to scratch_job.txt
   ```
2. Run the default sandbox harness to tailor a resume:
   ```bash
   venv\Scripts\python src/cli/sandbox_harness.py
   ```
   *Expected Outcome*: Streamed resume tokens will print live in the console, and the output will write to `data/sandbox/sandbox_output.md`.

3. Run the harness for a cover letter:
   ```bash
   venv\Scripts\python src/cli/sandbox_harness.py --type cover_letter
   ```
   *Expected Outcome*: Streamed cover letter tokens will print live and write to `data/sandbox/sandbox_output.md`.

4. Test error toast alerts:
   - Temporarily rename the input scratch file (`data/sandbox/scratch_job.txt` -> `data/sandbox/scratch_job_temp.txt`) and run:
     ```bash
     venv\Scripts\python src/cli/sandbox_harness.py
     ```
   - *Expected Outcome*: Command exits with code 1, prints error console logs, and pops a native Windows notification toast saying the scratch file is missing. Restore filename when done.

# Feature Specification: Ollama Prompt Sandbox Harness

**Feature Branch**: `002-ollama-prompt-sandbox`

**Created**: 2026-05-26

**Status**: Draft

**Input**: User description: "Create a new feature specification for the "Ollama Prompt Sandbox Harness". The system must provide a standalone script that bypasses external ingestion and database tracking loops. It must read raw job text from a local target scratch file, load the verified local profile assets, execute local Ollama inference under constrained system priority and thread structures, and output a direct rendering markdown stream to a test output file for rapid iterative review."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Rapid Prompt Iteration via Local Scratch Input (Priority: P1)

As a developer/user of the job-hunt engine, I want to quickly test and iterate on prompt structures or model generation by writing a job description directly into a local text file and running a single script to generate a tailored document, without writing to the database or triggering scraper loops.

**Why this priority**: This is the core value of the sandbox harness. It allows instant verification of prompt templates, model outputs, and reference assets loading without database side effects or network scraper overhead.

**Independent Test**: Write a job description to a scratch file, run the script, and verify that the output markdown file is created containing a tailored document.

**Acceptance Scenarios**:

1. **Given** a local scratch file with a raw job description and a master profile file, **When** the user runs the sandbox script, **Then** the system loads both, calls Ollama, and writes the resulting tailored resume/cover letter to the test output file in markdown format.
2. **Given** a missing scratch file, **When** the user runs the sandbox script, **Then** the system displays a native Windows toast notification via PowerShell (identical to the main pipeline's toast configuration), prints a clear console error, and exits without calling Ollama.

---

### User Story 2 - Real-Time Streaming Output (Priority: P2)

As a developer iterating on prompts, I want to see the LLM's response in real-time as it is being generated (streamed) so that I do not have to wait for the entire inference to complete before checking formatting, tone, or alignment.

**Why this priority**: Streaming makes the iterative review loop much faster, letting the developer immediately abort or identify formatting issues.

**Independent Test**: Run the script and observe that the markdown output file is written chunk-by-chunk and the console displays the streaming output in real-time.

**Acceptance Scenarios**:

1. **Given** the sandbox script is running, **When** Ollama begins generating the response, **Then** the system streams the output directly to the console in real-time and continuously appends or writes it to the test output file.

---

### User Story 3 - Constrained Inference Execution (Priority: P3)

As a developer running the sandbox on my local machine, I want the execution to respect system resources so that it does not lock up my workstation during heavy local inference.

**Why this priority**: Ensures the sandbox conforms to the same system resource rules as the main daemon (capping CPU threads at 50% and running at low OS process priority).

**Independent Test**: Run the script and check CPU usage / process priority in Windows Task Manager or standard OS tools.

**Acceptance Scenarios**:

1. **Given** the sandbox script is running, **When** local Ollama inference is executing, **Then** the process runs at below-normal priority on Windows (or nice 10 on POSIX) and the API request limits threads to 50% of available cores.

### Edge Cases

- **Ollama Offline**: If the local Ollama service is not running or unreachable, the system must print a user-friendly error message detailing how to start it (e.g., `ollama serve`), display a native Windows toast notification via PowerShell, and exit gracefully.
- **Missing Local Profile Assets**: If the master profile or writing style guide files are missing or malformed, the script must display a native Windows toast notification via PowerShell indicating which file is missing/corrupt, print a clear console error, and exit without invoking the LLM.
- **Overwrite Confirmation / Safe Overwrites**: If the output file already exists, the script should overwrite it silently (as it is a rapid development sandbox) or provide an option to do so, preventing user blockages during iterative runs.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide a standalone Python script (e.g., `src/cli/sandbox_harness.py` or similar CLI utility) that can be executed independently.
- **FR-002**: The sandbox script MUST NOT connect to or modify the SQLite database (`job_hunt.db`), nor trigger any external Firecrawl scraping or Google Drive syncing loops.
- **FR-003**: The script MUST read the raw job description text from a local scratch file (defaulting to `data/sandbox/scratch_job.txt`).
- **FR-004**: The script MUST load verified local profile assets (`config/master_profile.json`, `config/writing_style_guide.md`, and `config/summary_benchmarks.md`) to inject into the LLM prompts.
- **FR-005**: The script MUST execute Ollama inference with constrained resource limits: thread count capped at 50% of total logical cores (using `max(1, total_cores // 2)`), and process priority set to `BELOW_NORMAL_PRIORITY_CLASS` on Windows (or nice `10` on POSIX).
- **FR-006**: The script MUST support rendering the output as a stream (chunk-by-chunk) to both the console and a test markdown output file (defaulting to `data/sandbox/sandbox_output.md`).
- **FR-007**: The script MUST accept command-line arguments to specify:
  - Document type: `--type` (`resume` or `cover_letter`, defaulting to `resume`).
  - Model selection: `--model` (defaulting to `'llama3'` to remain natively paired with `src/tailoring/ollama_client.py`, but accepting any alternate local model string, e.g. `--model llama3.1`, for benchmarking).
  - Input path: `--input` (default: `data/sandbox/scratch_job.txt`).
  - Output path: `--output` (default: `data/sandbox/sandbox_output.md`).
- **FR-008**: The script MUST strictly reuse the default prompts and tailoring logic from the main tailoring module (`src/tailoring/ollama_client.py`) by importing and executing the exact same prompt assembly logic. It MUST dynamically load system instructions from the core reference files (`config/writing_style_guide.md`) and benchmarks (`config/summary_benchmarks.md`) to prevent configuration and prompt drift.

### Key Entities *(include if feature involves data)*

- **Job Description Scratch File**: A local plain text file containing raw job posting text.
- **Master Profile**: The user's master resume data, loaded from `config/master_profile.json`.
- **Reference Assets**: The writing style guide (`config/writing_style_guide.md`) and summary benchmarks (`config/summary_benchmarks.md`).
- **Sandbox Output File**: A markdown file containing the generated tailored resume or cover letter.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The sandbox execution starts and begins streaming output within 3 seconds of command invocation (excluding cold startup/model loading time in Ollama).
- **SC-002**: Verifiable database isolation: Running the sandbox script does NOT modify the `job_hunt.db` file or increment any database timestamps or records.
- **SC-003**: CPU thread usage: The script correctly configures the Ollama client options to use exactly `max(1, total_cores // 2)` threads.
- **SC-004**: Process priority: During inference execution, the OS process priority is verified to be `BELOW_NORMAL_PRIORITY_CLASS` on Windows.

## Assumptions

- The user has a running local Ollama instance on `localhost:11434` with the specified model already pulled.
- The user has already created a master profile and reference assets under the `config/` directory.
- Standard output file creation permissions exist in the project workspace (specifically within the `data/sandbox/` directory).

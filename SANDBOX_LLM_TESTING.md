# Standard Operating Procedure: Ollama Prompt Sandbox Harness

This document serves as the day-to-day Standard Operating Procedure (SOP) for using the Ollama Prompt Sandbox Harness to test, analyze, and iterate on document tailoring prompts.

---

## 1. Environment Setup

The sandbox harness is designed to run locally and bypasses database logging and scraping loops. To prepare your scratch input environment:

1. **Ensure Directory Structure**: Ensure the sandbox folder exists in the project root:
   ```bash
   mkdir -p data/sandbox
   ```
   *(Note: The entire `data/` directory is registered in `.gitignore` to prevent raw job description text and generated resumes or cover letters containing PII from leaking to GitHub).*

2. **Populate Scratch File**: Write the raw target job description text into the default input file:
   - **Path**: `data/sandbox/scratch_job.txt`
   - **Content**: Copy and paste the entire job listing (including company details, requirements, and responsibilities) directly into this file.

---

## 2. CLI Command Reference

Execute the harness from the root directory of the repository using the Python interpreter inside the virtual environment (`venv`).

### Default Execution
Tailor a resume using the default `llama3` model:
```bash
venv\Scripts\python src/cli/sandbox_harness.py
```
*Output*: Streams the tailored resume output live to the terminal console and writes it to the default output file `data/sandbox/sandbox_output.md`.

### Cover Letter Targeting
Tailor a cover letter instead of a resume:
```bash
venv\Scripts\python src/cli/sandbox_harness.py --type cover_letter
```
*Output*: Streams the tailored cover letter live and writes it to `data/sandbox/sandbox_output.md`.

### Model Switching Benchmarking
Benchmark prompt tailoring with an alternate locally installed Ollama model (e.g., `llama3.1`):
```bash
venv\Scripts\python src/cli/sandbox_harness.py --model llama3.1
```

### Custom Path Testing
Override the default input and output file locations for custom test runs:
```bash
venv\Scripts\python src/cli/sandbox_harness.py --input data/custom_job.txt --output data/custom_output.md
```

---

## 3. Optimization Feedback Loop

You can adjust, tune, and optimize prompt outputs in real-time without modifying any application source code:

```mermaid
graph TD
    A[Run Sandbox CLI Harness] --> B[Review Output in sandbox_output.md]
    B --> C{Adjust Tone or Content?}
    C -- Yes --> D[Edit style guide or benchmarks in config/]
    D --> A
    C -- No --> E[Approve Prompt/Style Changes]
```

### Iteration Workflow
1. **Generate Baseline**: Run the default CLI command and review the resulting document in `data/sandbox/sandbox_output.md`.
2. **Refine Tone Rules**: Open the writing guide file `config/writing_style_guide.md` and edit or append specific wording rules (e.g., "Always use active action verbs", "Never write passive sentences").
3. **Refine Summaries**: Open `config/summary_benchmarks.md` to adjust bullet-point or professional statement templates.
4. **Re-Run Inference**: Run the sandbox script again.
5. **Verify Improvements**: Review the updated output file. Because the sandbox imports and runs the core tailoring payload logic, any improvements validated in this sandbox feedback loop are instantly active in the production daily scan pipeline.

---

## 4. Troubleshooting & Toast Notifications

The sandbox harness performs upfront environment checks before calling the local Ollama daemon. If any validation fails, the script triggers native Windows desktop toast notifications to alert you.

### Trigger Scenarios & Warnings

- **Missing Job Scratch File**:
  - *Console Error*: `ERROR - Scratch job file missing: data/sandbox/scratch_job.txt`
  - *Toast Notification*: **Title**: "Sandbox Harness Error" | **Message**: "The scratch job description input file is missing."
  - *Remedy*: Create `data/sandbox/scratch_job.txt` and populate it.

- **Missing Configuration Reference Assets**:
  - *Console Error*: `ERROR - Missing profile asset files: config/master_profile.json`
  - *Toast Notification*: **Title**: "Sandbox Harness Error" | **Message**: "One or more verified local profile assets are missing."
  - *Remedy*: Restore missing asset files under the `config/` folder.

- **Local Ollama Daemon Offline**:
  - *Console Error*: `ERROR - Local Ollama service is offline or unreachable at http://localhost:11434`
  - *Toast Notification*: **Title**: "Sandbox Harness Error" | **Message**: "Ollama service is offline. Please start 'ollama serve'."
  - *Remedy*: Start the local daemon by running `ollama serve` in a command line terminal.

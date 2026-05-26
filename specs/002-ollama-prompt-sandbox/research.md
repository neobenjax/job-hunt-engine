# Research Report: Ollama Prompt Sandbox Harness

This document consolidates findings, design decisions, and technology selections for the Ollama Prompt Sandbox Harness.

## Research Findings

### 1. Ollama Streaming Inference in Python
To support real-time streaming output (both to the console and appending to a local file), we must use the streaming capability of the `ollama` client library.
By default, the `Client.chat` or `Client.generate` methods return a dictionary with the complete response. However, passing `stream=True` returns a generator that yields response chunks as they become available.

Example python code for streaming:
```python
client = Client(host='http://localhost:11434')
response = client.chat(
    model='llama3',
    messages=[{'role': 'user', 'content': prompt}],
    stream=True,
    options={'num_thread': num_threads}
)

with open(output_path, 'w', encoding='utf-8') as f:
    for chunk in response:
        content = chunk['message']['content']
        print(content, end='', flush=True)
        f.write(content)
        f.flush()
```

### 2. Preventing Prompt and Code Drift
To ensure the sandbox tests the exact prompts and tailoring configuration used in production, the sandbox script must reuse the logic in `src/tailoring/ollama_client.py`.
However, the current `generate_tailored_document` in `ollama_client.py` executes synchronously and does not expose a streaming option or return a generator.

**Refactoring Decision**:
We will refactor `src/tailoring/ollama_client.py` slightly to separate the prompt assembly logic from the inference execution logic. 
Specifically, we will extract a helper function `prepare_tailoring_payload(job_description, master_profile, doc_type)` which builds the system prompt, user prompt, and options. 
Both the production pipeline (`generate_tailored_document`) and the sandbox harness script (`sandbox_harness.py`) will call this prompt assembly function. This ensures 100% alignment of the system instruction prompts, style guides, and master profile data.

### 3. Native Windows Toast Notifications via PowerShell
We need to display native toast notifications on launch/validation failures (e.g. missing scratch file).
The main orchestrator (`src/core/orchestrator.py`) already has a helper function `show_toast(title, message)` that spawns a powershell script in a background subprocess using `subprocess.Popen`.
We can import `show_toast` directly from `src/core/orchestrator.py` or refactor it into a shared utility file (e.g., `src/core/utils.py` or similar) to keep things clean.
Let's see if we should import it directly: `from core.orchestrator import show_toast`. That is very straightforward and requires no extra refactoring. Let's do that.

### 4. Process Priority and Core Capping
We need to ensure that the sandbox runs at below-normal priority.
The existing code in `src/tailoring/ollama_client.py` already sets priority:
```python
p = psutil.Process(os.getpid())
if os.name == 'nt':
    p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
else:
    p.nice(10)
```
We will copy or reuse this logic in the sandbox CLI script to set the priority for the entire duration of the harness run.

---

## Design Decisions

- **Decision 1**: Separate prompt compilation from inference in `src/tailoring/ollama_client.py` to allow the sandbox harness to stream Ollama output while sharing identical prompts.
  - **Rationale**: Prevents configuration drift and ensures any adjustments to prompts or style guides made in the sandbox are immediately active in the production pipeline.
- **Decision 2**: Import and use `show_toast` from `src/core/orchestrator.py` for alert windows.
  - **Rationale**: Follows DRY principle and leverages the verified native PowerShell toast launcher.
- **Decision 3**: Command-line interface uses `argparse` to allow overriding model, input scratch file, output file, and document type.
  - **Rationale**: Provides a standard, developer-friendly interface.

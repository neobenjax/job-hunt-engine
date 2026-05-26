# Quickstart: Ollama Prompt Sandbox Harness

This guide provides instructions on how to set up and run the Ollama Prompt Sandbox Harness.

## Setup Requirements

1. **Ollama Instance**: Ensure local Ollama is running and has the model pulled:
   ```bash
   ollama run llama3
   ```
2. **Scratch Directory**: Create the sandbox directory and input file inside the `data/` folder:
   ```bash
   mkdir -p data/sandbox
   ```
3. **Write Job Description**: Write the job listing you want to tailor into `data/sandbox/scratch_job.txt`.

## Running the Sandbox

Run the sandbox harness script from the project root directory:

```bash
# Default execution (Tailors resume using llama3)
python src/cli/sandbox_harness.py

# Tailor a cover letter instead of a resume
python src/cli/sandbox_harness.py --type cover_letter

# Use a different local Ollama model
python src/cli/sandbox_harness.py --model llama3.1

# Configure custom input and output paths
python src/cli/sandbox_harness.py --input data/sandbox/custom_job.txt --output data/sandbox/custom_output.md
```

## Observing Output
- The generated document stream will print live to your terminal console as it is generated.
- The same markdown stream will concurrently be appended to the output file (defaulting to `data/sandbox/sandbox_output.md`).
- If any file or service check fails, a native Windows toast notification will alert you of the diagnostic issue.

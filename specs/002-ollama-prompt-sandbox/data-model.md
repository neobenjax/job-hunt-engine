# Data Model & File Structures: Ollama Prompt Sandbox Harness

This document describes the structure of the input files, output files, and data structures utilized by the sandbox harness.

## Input Scratch File
- **Path**: `data/sandbox/scratch_job.txt`
- **Format**: Plain text (UTF-8 or UTF-16).
- **Content**: The raw text of the job description to tailor against.

## Reference Profile Assets
- **Master Profile (`config/master_profile.json`)**: Contains structured JSON data about the user (education, work experience, skills).
- **Writing Style Guide (`config/writing_style_guide.md`)**: Markdown document detailing professional tone guidelines.
- **Summary Benchmarks (`config/summary_benchmarks.md`)**: Markdown benchmarks for resume summaries.

## CLI Parameter Interface
The sandbox harness receives configuration options via command-line arguments:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--type` | string | `resume` | Document type to generate: `resume` or `cover_letter`. |
| `--model`| string | `llama3` | Local Ollama model to use for inference. |
| `--input`| string | `data/sandbox/scratch_job.txt` | File path to read raw job text from. |
| `--output`| string | `data/sandbox/sandbox_output.md` | File path to write streaming markdown results. |

## Output Markdown Stream
- **Path**: `data/sandbox/sandbox_output.md`
- **Format**: Markdown (`.md`) formatted text.
- **Access Pattern**: File is opened in write mode (`w`), cleared at start, and written to chunk-by-chunk in real-time as token streaming progresses.

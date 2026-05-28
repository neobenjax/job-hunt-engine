# Data Model: Control Center

The Control Center UI does not introduce new database tables. Instead, it manages local file state.

## File Schemas

### Intercept Queue
- **File**: `data/intercept.txt`
- **Format**: Plain text, one URL per line, wrapped in single quotes.
- **Example**:
  ```text
  'https://example.com/job/1'
  'https://example.com/job/2'
  ```

### Sandbox Workspace
- **File**: `data/sandbox/scratch_job.txt`
- **Format**: Raw unformatted text representing a job description.

### Sandbox Output
- **File**: `data/sandbox/sandbox_output.md`
- **Format**: Rendered Markdown from the LLM prompt execution.

## UI State (Streamlit Session State)
- `is_running`: Boolean to disable buttons while a subprocess is active.
- `stdout_log`: String buffer containing real-time output from the `subprocess.Popen` stream.
- `subprocess_exit_code`: Integer to track success (0) or failure (!0) for UI banner display.

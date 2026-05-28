import streamlit as st
import os
import sys
import time
import subprocess
import threading
import queue

# Set page configuration
st.set_page_config(
    page_title="Streamlit Control Center",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling overrides (Theme is configured via config.toml)
custom_css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=JetBrains+Mono:wght@400;700&display=swap');

/* Global Font Override */
html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    font-family: 'Outfit', sans-serif;
}

/* Glassmorphism containers */
.glass-panel {
    background: rgba(30, 41, 59, 0.4);
    border: 1px solid rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(12px);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 24px;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.4);
}

/* Custom title gradients */
.gradient-title {
    background: linear-gradient(135deg, #38bdf8 0%, #3b82f6 50%, #8b5cf6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.8rem;
    font-weight: 800;
    margin-bottom: 10px;
    letter-spacing: -0.025em;
}

.gradient-subtitle {
    color: #94a3b8;
    font-size: 1.1rem;
    margin-bottom: 30px;
    font-weight: 300;
}

/* Custom buttons styling */
div.stButton > button {
    background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 20px;
    font-weight: 600;
    transition: all 0.2s ease-in-out;
}

div.stButton > button:hover:not(:disabled) {
    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
    box-shadow: 0 0 15px rgba(59, 130, 246, 0.4);
    transform: translateY(-1px);
}

div.stButton > button:active:not(:disabled) {
    transform: translateY(1px);
}

/* Visual indicators for disabled buttons */
div.stButton > button:disabled {
    background: #1e293b !important;
    color: #64748b !important;
    border: 1px solid rgba(255, 255, 255, 0.05) !important;
    box-shadow: none !important;
    transform: none !important;
    cursor: not-allowed !important;
    opacity: 0.6;
}

/* Sidebar border polishing */
[data-testid="stSidebar"] {
    border-right: 1px solid rgba(255, 255, 255, 0.05);
}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# -------------------------------------------------------------
# T004: Native File & Directory Initialization Logic
# -------------------------------------------------------------
def initialize_files():
    """Programmatically initialize directories and data placeholders."""
    os.makedirs("data", exist_ok=True)
    os.makedirs("data/sandbox", exist_ok=True)
    
    required_files = {
        "data/intercept.txt": "",
        "data/sandbox/scratch_job.txt": "",
        "data/sandbox/sandbox_output.md": ""
    }
    
    for filepath, default_content in required_files.items():
        if not os.path.exists(filepath):
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(default_content)

# Initialize files immediately on startup
initialize_files()

# -------------------------------------------------------------
# Thread-Safe Process Execution Runner (T005 & Edge Cases)
# -------------------------------------------------------------
class ProcessRunner:
    def __init__(self):
        self.is_running = False
        self.output = ""
        self.exit_code = None
        self.lock = threading.Lock()

    def run_command(self, cmd_args):
        with self.lock:
            self.is_running = True
            self.output = ""
            self.exit_code = None

        def worker():
            creationflags = 0
            if sys.platform == "win32":
                creationflags = 0x00004000  # BELOW_NORMAL_PRIORITY_CLASS
                
            try:
                # Start subprocess
                process = subprocess.Popen(
                    cmd_args,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    bufsize=1,
                    creationflags=creationflags
                )
                
                out_queue = queue.Queue()
                
                # Stream readers
                def read_stream(stream, q, label=""):
                    for line in iter(stream.readline, ''):
                        q.put(f"{label}{line}")
                    stream.close()
                    
                t_out = threading.Thread(target=read_stream, args=(process.stdout, out_queue))
                t_err = threading.Thread(target=read_stream, args=(process.stderr, out_queue))
                t_out.daemon = True
                t_err.daemon = True
                t_out.start()
                t_err.start()
                
                # Keep checking process status and queue
                while process.poll() is None or not out_queue.empty():
                    lines = []
                    while True:
                        try:
                            line = out_queue.get_nowait()
                            lines.append(line)
                        except queue.Empty:
                            break
                    if lines:
                        with self.lock:
                            self.output += "".join(lines)
                    time.sleep(0.05)
                
                # Final flush
                t_out.join(timeout=1.0)
                t_err.join(timeout=1.0)
                lines = []
                while not out_queue.empty():
                    lines.append(out_queue.get_nowait())
                if lines:
                    with self.lock:
                        self.output += "".join(lines)
                        
                exit_code = process.poll()
                with self.lock:
                    self.exit_code = exit_code
                    self.is_running = False
                    
            except Exception as e:
                with self.lock:
                    self.exit_code = -1
                    self.is_running = False
                    self.output += f"\n[CRITICAL ERROR] Failed to run command: {str(e)}"

        t = threading.Thread(target=worker)
        t.daemon = True
        t.start()

# Initialize runner inside session state
if "runner" not in st.session_state:
    st.session_state.runner = ProcessRunner()

# Initialize Sandbox Text state from disk once
if "sandbox_text" not in st.session_state:
    try:
        with open("data/sandbox/scratch_job.txt", "r", encoding="utf-8") as f:
            st.session_state.sandbox_text = f.read()
    except Exception:
        st.session_state.sandbox_text = ""

runner = st.session_state.runner

# -------------------------------------------------------------
# T006: Main Page Layout & Sidebar Navigation
# -------------------------------------------------------------
# Header Panel
st.markdown('<div class="gradient-title">Job Hunt Engine</div>', unsafe_allow_html=True)
st.markdown('<div class="gradient-subtitle">Streamlit Control Center Dashboard</div>', unsafe_allow_html=True)

# Navigation
app_mode = st.sidebar.radio(
    "Select Interface Mode",
    ["Intercept Manager", "Sandbox Playground"]
)

# Sidebar System Health Status Panel
st.sidebar.markdown("---")
st.sidebar.subheader("System Status")
st.sidebar.markdown(f"**Application Mode:** `{app_mode}`")
st.sidebar.markdown(f"**Process State:** `{'RUNNING' if runner.is_running else 'IDLE'}`")
if runner.exit_code is not None:
    st.sidebar.markdown(f"**Last Exit Code:** `{runner.exit_code}`")

# URL Helper Functions
def validate_url(url: str) -> bool:
    import re
    pattern = re.compile(r'^https?://[^\s/$.?#].[^\s]*$', re.IGNORECASE)
    return bool(pattern.match(url))

def load_current_queue():
    if not os.path.exists("data/intercept.txt"):
        return []
    try:
        with open("data/intercept.txt", "r", encoding="utf-8") as f:
            return [line.strip().strip("'") for line in f if line.strip()]
    except Exception as e:
        st.error(f"Failed to read queue: {str(e)}")
        return []

def clear_queue_file():
    try:
        with open("data/intercept.txt", "w", encoding="utf-8") as f:
            pass
        return True
    except Exception as e:
        st.error(f"Failed to clear queue: {str(e)}")
        return False

# -------------------------------------------------------------
# Intercept Manager Mode
# -------------------------------------------------------------
if app_mode == "Intercept Manager":
    st.markdown('<div class="glass-panel"><h3>Intercept Queue Manager</h3><p>Manage job URLs and trigger the core orchestrator daemon.</p></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="glass-panel"><h4>Add Job URLs</h4></div>', unsafe_allow_html=True)
        # Initialize text area state if not present
        if "urls_input_value" not in st.session_state:
            st.session_state.urls_input_value = ""

        # Text input area
        urls_input = st.text_area(
            "Enter job posting URLs (one per line):",
            value=st.session_state.urls_input_value,
            height=150,
            disabled=runner.is_running,
            placeholder="https://example.com/job/1\nhttps://example.com/job/2"
        )
        st.session_state.urls_input_value = urls_input
        
        col_btn1, col_btn2 = st.columns([1, 1])
        with col_btn1:
            if st.button("Append to Queue", disabled=runner.is_running, use_container_width=True):
                urls = [line.strip() for line in urls_input.split("\n") if line.strip()]
                if not urls:
                    st.warning("Please enter at least one URL.")
                else:
                    invalid_urls = [u for u in urls if not validate_url(u)]
                    if invalid_urls:
                        st.error(f"Invalid protocol in URLs (must use http/https):\n" + "\n".join(invalid_urls))
                    else:
                        try:
                            with open("data/intercept.txt", "a", encoding="utf-8") as f:
                                for url in urls:
                                    f.write(f"'{url}'\n")
                            st.session_state.urls_input_value = ""  # Wipe text area
                            st.success(f"Appended {len(urls)} URL(s) to intercept queue!")
                            time.sleep(1.0)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to save URLs: {str(e)}")
                            
        with col_btn2:
            if st.button("Clear Queue File", disabled=runner.is_running, use_container_width=True):
                if clear_queue_file():
                    st.session_state.urls_input_value = ""  # Wipe text area
                    st.success("Queue file cleared!")
                    time.sleep(1.0)
                    st.rerun()

        # Display current queue
        st.markdown("##### Current Queue Status")
        current_queue = load_current_queue()
        if current_queue:
            st.code("\n".join(current_queue), language="text")
        else:
            st.info("Queue is currently empty.")

    with col2:
        st.markdown('<div class="glass-panel"><h4>Execute Orchestrator Daemon</h4></div>', unsafe_allow_html=True)
        st.write("Trigger the background processing engine to ingest job postings, parse them via LLM and deduplicate against database records.")
        
        # Execute button
        if st.button("🚀 Run Orchestrator", disabled=runner.is_running, use_container_width=True):
            st.session_state.urls_input_value = ""  # Wipe text area
            runner.run_command(["python", "src/core/orchestrator.py", "--force-run"])
            st.rerun()

        # Execution output logs container
        st.markdown("##### Real-Time Logs Output")
        
        if runner.is_running:
            # Active non-blocking streaming UI loop
            with st.spinner("Orchestrator daemon is currently running..."):
                log_box = st.empty()
                while runner.is_running:
                    with runner.lock:
                        curr_out = runner.output
                    log_box.code(curr_out if curr_out else "Initializing command stream...", language="text")
                    time.sleep(0.2)
            st.rerun()
        else:
            if runner.exit_code is not None:
                if runner.exit_code == 0:
                    st.success("Orchestrator run completed successfully!")
                else:
                    st.error(f"Orchestrator failed with exit code: {runner.exit_code}")
                    # Prominent warning context display
                    st.warning("⚠️ Review stdout/stderr output below for detailed crash context.")
            
            if runner.output:
                st.code(runner.output, language="text")
            else:
                st.write("No output log. Click Run Orchestrator above to start processing.")

# -------------------------------------------------------------
# Sandbox Playground Mode
# -------------------------------------------------------------
elif app_mode == "Sandbox Playground":
    st.markdown('<div class="glass-panel"><h3>Sandbox Testing Playground</h3><p>Iterate and test document generation using scratch files.</p></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="glass-panel"><h4>Sandbox Workspace</h4></div>', unsafe_allow_html=True)
        
        # Bi-directional text area (T012) - Reactive change handler without widget keys
        scratch_val = st.text_area(
            "Scratch Job Description:",
            value=st.session_state.sandbox_text,
            height=300,
            disabled=runner.is_running,
            placeholder="Paste raw job description here to tailor resume/cover letter..."
        )
        
        # Write changes back to file immediately if edited
        if scratch_val != st.session_state.sandbox_text:
            st.session_state.sandbox_text = scratch_val
            try:
                with open("data/sandbox/scratch_job.txt", "w", encoding="utf-8") as f:
                    f.write(scratch_val)
            except Exception as e:
                st.error(f"Failed to save scratch job: {str(e)}")
        
        # Reset Workflow Button (T015)
        if st.button("🔄 Reset Workflow", disabled=runner.is_running, use_container_width=True):
            try:
                # Wipe files
                with open("data/sandbox/scratch_job.txt", "w", encoding="utf-8") as f:
                    f.write("")
                with open("data/sandbox/sandbox_output.md", "w", encoding="utf-8") as f:
                    f.write("")
                st.session_state.sandbox_text = ""
                runner.output = ""
                runner.exit_code = None
                st.success("Workflow reset successfully!")
                time.sleep(1.0)
                st.rerun()
            except Exception as e:
                st.error(f"Failed to reset workflow files: {str(e)}")

    with col2:
        st.markdown('<div class="glass-panel"><h4>Harness Configuration</h4></div>', unsafe_allow_html=True)
        
        # Dropdown to select document type (T013)
        doc_type = st.selectbox(
            "Target Document Type:",
            options=["resume", "cover_letter"],
            disabled=runner.is_running
        )
        
        # Model input
        model_name = st.text_input(
            "Ollama Model Name:",
            value="llama3",
            disabled=runner.is_running
        )
        
        # Run button
        if st.button("🚀 Run Sandbox Harness", disabled=runner.is_running, use_container_width=True):
            runner.run_command(["python", "src/cli/sandbox_harness.py", "--type", doc_type, "--model", model_name])
            st.rerun()
            
        # Logging container
        if runner.is_running:
            with st.spinner("Sandbox execution is active..."):
                log_box = st.empty()
                while runner.is_running:
                    with runner.lock:
                        curr_out = runner.output
                    log_box.code(curr_out if curr_out else "Initializing harness...", language="text")
                    time.sleep(0.2)
            st.rerun()
        else:
            if runner.exit_code is not None:
                if runner.exit_code == 0:
                    st.success("Sandbox harness run completed successfully!")
                else:
                    st.error(f"Sandbox harness failed with exit code: {runner.exit_code}")
                    st.warning("⚠️ Review stdout/stderr output below for detailed crash context.")
            
            if runner.output:
                st.markdown("##### Execution Logs")
                st.code(runner.output, language="text")
            
    # Tailored Document Viewer (T014)
    st.markdown("---")
    st.markdown("### Generated Output Document Viewer")
    
    # Read sandbox_output.md if it has contents
    output_content = ""
    if os.path.exists("data/sandbox/sandbox_output.md"):
        try:
            with open("data/sandbox/sandbox_output.md", "r", encoding="utf-8") as f:
                output_content = f.read()
        except Exception as e:
            st.error(f"Error reading sandbox output file: {str(e)}")
            
    if output_content.strip():
        # Toggle between raw and rendered markdown views
        view_mode = st.radio(
            "Display Mode:",
            options=["Visually Rendered", "Raw Markdown Text"],
            horizontal=True
        )
        
        if view_mode == "Visually Rendered":
            st.markdown(output_content)
        else:
            st.code(output_content, language="markdown")
    else:
        st.info("No generated document found. Run the Sandbox Harness to produce tailoring outputs.")

import os
import sys
import argparse
import psutil
import json
import logging
from ollama import Client

# Configure logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add 'src' directory to sys.path to resolve imports cleanly
src_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if src_path not in sys.path:
    sys.path.append(src_path)

from core.orchestrator import show_toast
from tailoring.ollama_client import prepare_tailoring_payload

def check_ollama_status(host='http://localhost:11434'):
    """Check if the local Ollama instance is running and reachable."""
    import urllib.request
    try:
        # Simple HTTP request to Ollama service endpoint
        with urllib.request.urlopen(host, timeout=2.0) as response:
            if response.status == 200:
                return True
    except Exception:
        pass
    return False

def configure_process_priority():
    """Lower process priority to BELOW_NORMAL_PRIORITY_CLASS on Windows (or nice 10 on POSIX)."""
    p = psutil.Process(os.getpid())
    try:
        if os.name == 'nt':
            p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
            logger.info("Configured process priority to BELOW_NORMAL_PRIORITY_CLASS (Windows).")
        else:
            p.nice(10)
            logger.info("Configured process priority to nice level 10 (POSIX).")
    except Exception as e:
        logger.warning(f"Could not adjust process priority: {e}")

def main():
    parser = argparse.ArgumentParser(description="Ollama Prompt Sandbox Harness")
    parser.add_argument(
        '--type',
        choices=['resume', 'cover_letter'],
        default='resume',
        help="Type of document to generate (default: resume)"
    )
    parser.add_argument(
        '--model',
        default='llama3',
        help="Local Ollama model to use (default: llama3)"
    )
    parser.add_argument(
        '--input',
        default=os.path.join('data', 'sandbox', 'scratch_job.txt'),
        help="Path to the scratch job description file"
    )
    parser.add_argument(
        '--output',
        default=os.path.join('data', 'sandbox', 'sandbox_output.md'),
        help="Path to output the generated markdown stream"
    )
    
    args = parser.parse_args()
    
    # 1. Verify input scratch file
    if not os.path.exists(args.input):
        err_msg = f"Scratch job file missing: {args.input}"
        logger.error(err_msg)
        show_toast("Sandbox Harness Error", "The scratch job description input file is missing.")
        sys.exit(1)
        
    # 2. Verify local profile assets
    master_profile_path = os.path.join('config', 'master_profile.json')
    style_guide_path = os.path.join('config', 'writing_style_guide.md')
    benchmarks_path = os.path.join('config', 'summary_benchmarks.md')
    
    missing_assets = []
    for path in [master_profile_path, style_guide_path, benchmarks_path]:
        if not os.path.exists(path):
            missing_assets.append(path)
            
    if missing_assets:
        err_msg = f"Missing profile asset files: {', '.join(missing_assets)}"
        logger.error(err_msg)
        show_toast("Sandbox Harness Error", "One or more verified local profile assets are missing.")
        sys.exit(1)
        
    # Load master profile JSON
    try:
        with open(master_profile_path, 'r', encoding='utf-8') as f:
            master_profile = json.load(f)
    except Exception as e:
        err_msg = f"Failed to load or parse master profile JSON: {e}"
        logger.error(err_msg)
        show_toast("Sandbox Harness Error", "Master profile JSON is corrupt or cannot be read.")
        sys.exit(1)
        
    # 3. Check Ollama Status
    if not check_ollama_status():
        err_msg = "Local Ollama service is offline or unreachable at http://localhost:11434"
        logger.error(err_msg)
        print("\n[ERROR] Local Ollama service is not running.")
        print("Please start the service (e.g., run 'ollama serve' in a terminal) and try again.\n")
        show_toast("Sandbox Harness Error", "Ollama service is offline. Please start 'ollama serve'.")
        sys.exit(1)
        
    # Read job description scratch file
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            job_description = f.read()
    except Exception as e:
        err_msg = f"Failed to read scratch job file: {e}"
        logger.error(err_msg)
        show_toast("Sandbox Harness Error", "Failed to read job description from scratch file.")
        sys.exit(1)
        
    # 4. Prepare tailoring payload (reuses core tailoring logic to prevent prompt/code drift)
    system_prompt, user_prompt, num_ctx, num_thread = prepare_tailoring_payload(
        job_description, master_profile, args.type
    )
    
    # 5. Apply resource constraints and process priority lowering
    configure_process_priority()
    logger.info(f"Ollama execution threads capped at: {num_thread}")
    
    # Ensure output directory exists
    output_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(output_dir, exist_ok=True)
    
    # 6. Execute streaming Ollama inference
    client = Client(host='http://localhost:11434')
    logger.info(f"Starting local Ollama inference using model '{args.model}' (type: {args.type})...")
    print(f"\n--- Tailoring Stream Output ({args.type}) ---")
    
    try:
        response_stream = client.chat(
            model=args.model,
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt},
            ],
            options={
                'num_thread': num_thread,
                'num_ctx': num_ctx,
            },
            stream=True
        )
        
        with open(args.output, 'w', encoding='utf-8') as out_file:
            for chunk in response_stream:
                content = chunk.get('message', {}).get('content', '')
                print(content, end='', flush=True)
                out_file.write(content)
                out_file.flush()
                
        print("\n\n--- Stream Completed Successfully ---")
        logger.info(f"Tailored output saved successfully to: {args.output}")
        
    except Exception as e:
        err_msg = f"Ollama streaming inference failed: {e}"
        logger.error(err_msg)
        print(f"\n[ERROR] Inference failed: {e}\n")
        show_toast("Sandbox Harness Error", "Local Ollama inference failed during document tailoring.")
        sys.exit(1)

if __name__ == "__main__":
    main()

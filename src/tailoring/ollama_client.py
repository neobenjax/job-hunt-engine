import os
import psutil
from ollama import Client
import logging
import json

logger = logging.getLogger(__name__)

def get_thread_limit():
    """Enforce 50% max hardware thread capping (FR-023)."""
    total_cores = os.cpu_count() or 4
    limit = max(1, total_cores // 2)
    return limit

def load_reference_assets():
    """Inject style guide and benchmarks."""
    style_guide = ""
    benchmarks = ""
    try:
        with open("config/writing_style_guide.md", "r", encoding="utf-8") as f:
            style_guide = f.read()
        with open("config/summary_benchmarks.md", "r", encoding="utf-8") as f:
            benchmarks = f.read()
    except Exception as e:
        logger.error(f"Error loading reference assets: {e}")
        
    return style_guide, benchmarks

def prepare_tailoring_payload(job_description, master_profile, doc_type="resume"):
    """Assemble prompt messages and model configurations."""
    style_guide, benchmarks = load_reference_assets()
    num_ctx = 4096
    num_thread = get_thread_limit()
    
    profile_json = json.dumps(master_profile, indent=2)
    
    system_prompt = (
        f"You are an expert career agent. Adhere strictly to the following writing style:\n"
        f"{style_guide}\n\n"
        f"Use the following master profile as the absolute truth (DO NOT hallucinate/fabricate):\n"
        f"{profile_json}\n"
    )
    
    if doc_type == "resume":
        user_prompt = (
            f"Generate a tailored resume based on this job description:\n{job_description}\n"
            f"Reference these summary benchmarks for the professional summary:\n{benchmarks}"
        )
    else:
        user_prompt = (
            f"Generate a tailored cover letter for this job description:\n{job_description}\n"
        )
        
    return system_prompt, user_prompt, num_ctx, num_thread

def generate_tailored_document(job_description, master_profile, doc_type="resume"):
    """
    Implement Ollama integration without PII leaks.
    doc_type: 'resume' or 'cover_letter'
    """
    client = Client(host='http://localhost:11434')
    
    system_prompt, user_prompt, num_ctx, num_thread = prepare_tailoring_payload(
        job_description, master_profile, doc_type
    )
        
    logger.info(f"Generating {doc_type} using local Ollama (capping at {num_thread} threads)...")
    
    # Lower process priority to BELOW_NORMAL_PRIORITY_CLASS on Windows per FR-008 / FR-023
    p = psutil.Process(os.getpid())
    try:
        original_priority = p.nice()
        if os.name == 'nt':
            p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
        else:
            p.nice(10)  # Standard nice value for POSIX
    except Exception as prio_err:
        logger.warning(f"Could not lower process priority: {prio_err}")
        original_priority = None

    try:
        response = client.chat(
            model='llama3',
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt},
            ],
            options={
                'num_thread': num_thread,
                'num_ctx': num_ctx,
            }
        )
        return response['message']['content']
    except Exception as e:
        logger.error(f"Ollama inference failed: {e}")
        return None
    finally:
        if original_priority is not None:
            try:
                p.nice(original_priority)
            except Exception as prio_err:
                logger.warning(f"Could not restore process priority: {prio_err}")


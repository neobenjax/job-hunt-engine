import pytest
import json
from tailoring.ollama_client import prepare_tailoring_payload

def test_prepare_tailoring_payload_resume():
    """Verify that prepare_tailoring_payload builds correct system and user prompts for resume."""
    job_desc = "Looking for a Senior Python Developer with 5 years experience."
    master_profile = {"personal_info": {"full_name": "Benjamin Sanchez"}, "experience": []}
    
    sys_prompt, user_prompt, num_ctx, num_thread = prepare_tailoring_payload(
        job_desc, master_profile, doc_type="resume"
    )
    
    assert sys_prompt is not None
    assert user_prompt is not None
    assert isinstance(num_ctx, int)
    assert isinstance(num_thread, int)
    
    # Ensure profile contents are in the system prompt
    assert "Benjamin Sanchez" in sys_prompt
    
    # Ensure job description is in the user prompt
    assert job_desc in user_prompt
    # Since it's a resume, it should mention summary benchmarks
    assert "Reference these summary benchmarks" in user_prompt

def test_prepare_tailoring_payload_cover_letter():
    """Verify prompt assembly for cover letter type."""
    job_desc = "Backend Dev role with SQL."
    master_profile = {"personal_info": {"full_name": "Benjamin Sanchez"}}
    
    sys_prompt, user_prompt, num_ctx, num_thread = prepare_tailoring_payload(
        job_desc, master_profile, doc_type="cover_letter"
    )
    
    assert sys_prompt is not None
    assert user_prompt is not None
    
    assert "Benjamin Sanchez" in sys_prompt
    assert job_desc in user_prompt
    # For cover letter, we should NOT include summary benchmarks
    assert "Reference these summary benchmarks" not in user_prompt

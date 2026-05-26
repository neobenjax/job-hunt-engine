import pytest
import os
import json
import sys
from unittest.mock import MagicMock, patch

# Add src to python path for testing
src_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
if src_path not in sys.path:
    sys.path.append(src_path)

from cli.sandbox_harness import main

def test_sandbox_harness_missing_input(monkeypatch, tmp_path):
    """Test that sandbox harness exits and triggers toast when input scratch file is missing."""
    test_input = tmp_path / "nonexistent_job.txt"
    test_output = tmp_path / "output.md"
    
    # Mock CLI arguments
    args = MagicMock()
    args.type = "resume"
    args.model = "llama3"
    args.input = str(test_input)
    args.output = str(test_output)
    
    monkeypatch.setattr("argparse.ArgumentParser.parse_args", lambda self: args)
    
    # Mock show_toast to verify it gets called
    mock_toast = MagicMock()
    monkeypatch.setattr("cli.sandbox_harness.show_toast", mock_toast)
    
    # Run main and expect SystemExit(1)
    with pytest.raises(SystemExit) as excinfo:
        main()
        
    assert excinfo.value.code == 1
    mock_toast.assert_called_once_with("Sandbox Harness Error", "The scratch job description input file is missing.")

def test_sandbox_harness_missing_assets(monkeypatch, tmp_path):
    """Test that sandbox harness exits and triggers toast when assets are missing."""
    test_input = tmp_path / "scratch_job.txt"
    with open(test_input, "w") as f:
        f.write("Some job desc")
        
    test_output = tmp_path / "output.md"
    
    args = MagicMock()
    args.type = "resume"
    args.model = "llama3"
    args.input = str(test_input)
    args.output = str(test_output)
    
    monkeypatch.setattr("argparse.ArgumentParser.parse_args", lambda self: args)
    
    # Mock config files paths in script to a temporary directory where they don't exist
    monkeypatch.setattr("os.path.exists", lambda path: False if "config" in path else True)
    
    mock_toast = MagicMock()
    monkeypatch.setattr("cli.sandbox_harness.show_toast", mock_toast)
    
    with pytest.raises(SystemExit) as excinfo:
        main()
        
    assert excinfo.value.code == 1
    mock_toast.assert_called_once_with("Sandbox Harness Error", "One or more verified local profile assets are missing.")

@patch('cli.sandbox_harness.Client')
def test_sandbox_harness_success(mock_client_class, monkeypatch, tmp_path):
    """Test successful run of sandbox harness with mocked Ollama client."""
    test_input = tmp_path / "scratch_job.txt"
    with open(test_input, "w") as f:
        f.write("Python dev job")
        
    test_output = tmp_path / "output.md"
    
    args = MagicMock()
    args.type = "resume"
    args.model = "llama3"
    args.input = str(test_input)
    args.output = str(test_output)
    
    monkeypatch.setattr("argparse.ArgumentParser.parse_args", lambda self: args)
    
    # Mock file existence checks
    monkeypatch.setattr("os.path.exists", lambda path: True)
    
    # Mock master profile file loading
    mock_open = MagicMock(return_value=MagicMock(__enter__=MagicMock(return_value=MagicMock(read=MagicMock(return_value='{"personal_info": {"full_name": "Test User"}}')))))
    original_open = open
    monkeypatch.setattr("builtins.open", lambda filepath, *args, **kwargs: mock_open(filepath) if "master_profile.json" in str(filepath) or "scratch_job.txt" in str(filepath) else original_open(filepath, *args, **kwargs))
    
    # Mock Ollama status to be ONLINE
    monkeypatch.setattr("cli.sandbox_harness.check_ollama_status", lambda *args: True)
    
    # Mock prepare_tailoring_payload to return dummy prompts
    monkeypatch.setattr("cli.sandbox_harness.prepare_tailoring_payload", lambda *args: ("mock system prompt", "mock user prompt", 2048, 2))
    
    # Setup mock Ollama client response stream
    mock_client = MagicMock()
    mock_client_class.return_value = mock_client
    
    mock_stream = [
        {'message': {'content': 'Tailored '}},
        {'message': {'content': 'Resume '}},
        {'message': {'content': 'Content'}}
    ]
    mock_client.chat.return_value = mock_stream
    
    # Run sandbox main
    main()
    
    # Verify client chat options called correctly
    mock_client.chat.assert_called_once_with(
        model="llama3",
        messages=[
            {'role': 'system', 'content': 'mock system prompt'},
            {'role': 'user', 'content': 'mock user prompt'}
        ],
        options={'num_thread': 2, 'num_ctx': 2048},
        stream=True
    )
    
    # Verify output file content
    with open(test_output, "r", encoding="utf-8") as f:
        generated_content = f.read()
    assert generated_content == "Tailored Resume Content"

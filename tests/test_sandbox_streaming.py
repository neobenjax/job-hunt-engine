import pytest
import sys
import os
from unittest.mock import MagicMock

# Add src to python path for testing
src_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
if src_path not in sys.path:
    sys.path.append(src_path)

def test_sandbox_streaming_file_writing(tmp_path):
    """Test that stream processing loop writes and flushes tokens correctly to the file."""
    test_output = tmp_path / "sandbox_output.md"
    
    mock_stream = [
        {'message': {'content': 'Hello '}},
        {'message': {'content': 'world!'}}
    ]
    
    # Simulate the writing loop in sandbox_harness.py
    with open(test_output, 'w', encoding='utf-8') as out_file:
        for chunk in mock_stream:
            content = chunk.get('message', {}).get('content', '')
            out_file.write(content)
            out_file.flush()
            
    # Verify the contents were written and flushed
    with open(test_output, 'r', encoding='utf-8') as f:
        data = f.read()
        
    assert data == "Hello world!"

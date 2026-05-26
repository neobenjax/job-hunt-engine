import pytest
import os
import sys
from unittest.mock import MagicMock, patch

# Add src to python path for testing
src_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src'))
if src_path not in sys.path:
    sys.path.append(src_path)

from cli.sandbox_harness import configure_process_priority
from tailoring.ollama_client import get_thread_limit

def test_thread_limit_capping():
    """Verify get_thread_limit calculates thread count as 50% of available cores."""
    total_cores = os.cpu_count() or 4
    expected_limit = max(1, total_cores // 2)
    
    assert get_thread_limit() == expected_limit

@patch('psutil.Process')
def test_configure_process_priority_windows(mock_process_class, monkeypatch):
    """Test process priority adjustment on Windows."""
    mock_process = MagicMock()
    mock_process_class.return_value = mock_process
    
    monkeypatch.setattr("os.name", "nt")
    # import psutil and mock BELOW_NORMAL_PRIORITY_CLASS to some value
    import psutil
    monkeypatch.setattr("psutil.BELOW_NORMAL_PRIORITY_CLASS", 0x00004000)
    
    configure_process_priority()
    
    mock_process.nice.assert_called_once_with(psutil.BELOW_NORMAL_PRIORITY_CLASS)

@patch('psutil.Process')
def test_configure_process_priority_posix(mock_process_class, monkeypatch):
    """Test process priority adjustment on POSIX."""
    mock_process = MagicMock()
    mock_process_class.return_value = mock_process
    
    monkeypatch.setattr("os.name", "posix")
    
    configure_process_priority()
    
    mock_process.nice.assert_called_once_with(10)

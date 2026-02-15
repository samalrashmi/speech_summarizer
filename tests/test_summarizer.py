"""Tests for text truncation and summarizer interface."""
import pytest
from unittest.mock import Mock, MagicMock

from speech_summarizer.summarizer import ISummarizer, OpenAIChatSummarizer


def test_summarizer_interface():
    """Test that ISummarizer is a proper interface."""
    # Should not be able to instantiate directly
    with pytest.raises(TypeError):
        ISummarizer()  # type: ignore


def test_openai_summarizer_calls_client():
    """Test that OpenAIChatSummarizer calls OpenAI client correctly."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].message.content = "Test summary"
    mock_client.chat.completions.create.return_value = mock_response
    
    summarizer = OpenAIChatSummarizer(
        mock_client,
        model="gpt-4o-mini",
        task="Summarize this"  # Correct parameter name
    )
    
    result = summarizer.summarize("Test transcript")
    
    assert result == "Test summary"
    mock_client.chat.completions.create.assert_called_once()
    call_args = mock_client.chat.completions.create.call_args
    assert call_args.kwargs["model"] == "gpt-4o-mini"
    assert call_args.kwargs["temperature"] == 0.2
    
    messages = call_args.kwargs["messages"]
    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert "concise assistant" in messages[0]["content"]
    assert messages[1]["role"] == "user"
    assert "Summarize this" in messages[1]["content"]  # Task is in user message
    assert "Test transcript" in messages[1]["content"]


def test_truncation_logic():
    """Test text truncation function from web_app."""
    # Import the truncation function
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from speech_summarizer.web_app import _truncate_text
    
    # Test no truncation needed
    short_text = "Hello world"
    assert _truncate_text(short_text, 1000) == "Hello world"
    
    # Test truncation
    long_text = "x" * 10000
    truncated = _truncate_text(long_text, 100)  # 100 tokens = 400 chars max
    assert len(truncated) <= 400 + len("... [truncated]")
    assert truncated.endswith("... [truncated]")

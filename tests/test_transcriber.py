"""Tests for transcription interface and mocking."""
import pytest
from unittest.mock import Mock
from pathlib import Path

from speech_summarizer.transcriber import ITranscriber, OpenAIWhisperTranscriber


def test_transcriber_interface():
    """Test that ITranscriber is a proper interface."""
    with pytest.raises(TypeError):
        ITranscriber()  # type: ignore


def test_openai_transcriber_calls_client():
    """Test that OpenAIWhisperTranscriber calls OpenAI client correctly."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.text = "Transcribed text"
    mock_client.audio.transcriptions.create.return_value = mock_response
    
    transcriber = OpenAIWhisperTranscriber(
        mock_client,
        model="whisper-1",
        language="en"
    )
    
    # Create a temporary real file
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        test_path = Path(tmp.name)
        tmp.write(b"fake audio data")
    
    try:
        result = transcriber.transcribe(test_path)
        assert result == "Transcribed text"
        mock_client.audio.transcriptions.create.assert_called_once()
        call_args = mock_client.audio.transcriptions.create.call_args
        assert call_args.kwargs["model"] == "whisper-1"
        assert call_args.kwargs["language"] == "en"
    finally:
        test_path.unlink()


def test_openai_transcriber_no_language():
    """Test transcriber without language parameter."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.text = "Transcribed"
    mock_client.audio.transcriptions.create.return_value = mock_response
    
    transcriber = OpenAIWhisperTranscriber(
        mock_client,
        model="whisper-1",
        language=None
    )
    
    # Create a temporary real file
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        test_path = Path(tmp.name)
        tmp.write(b"fake audio data")
    
    try:
        result = transcriber.transcribe(test_path)
        call_args = mock_client.audio.transcriptions.create.call_args
        assert "language" not in call_args.kwargs or call_args.kwargs["language"] is None
    finally:
        test_path.unlink()

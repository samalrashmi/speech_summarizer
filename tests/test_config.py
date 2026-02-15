"""Tests for configuration loading."""
import tempfile
from pathlib import Path
import pytest

from speech_summarizer.config import ConfigLoader, AppConfig


def test_config_load_defaults():
    """Test loading config with minimal properties."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.properties', delete=False) as f:
        f.write("openai_api_key=test-key\n")
        config_path = Path(f.name)
    
    try:
        loader = ConfigLoader(config_path)
        config = loader.load()
        assert config.openai_api_key == "test-key"
        assert config.transcription_model == "whisper-1"
        assert config.chat_model == "gpt-4o-mini"
        assert config.record_seconds == 20
        assert config.max_context_tokens == 8000
    finally:
        config_path.unlink()


def test_config_load_custom_values():
    """Test loading config with custom values."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.properties', delete=False) as f:
        f.write("""
openai_api_key=custom-key
transcription_model=whisper-2
chat_model=gpt-4
record_seconds=30
max_context_tokens=4096
language=en
""")
        config_path = Path(f.name)
    
    try:
        loader = ConfigLoader(config_path)
        config = loader.load()
        assert config.openai_api_key == "custom-key"
        assert config.transcription_model == "whisper-2"
        assert config.chat_model == "gpt-4"
        assert config.record_seconds == 30
        assert config.max_context_tokens == 4096
        assert config.language == "en"
    finally:
        config_path.unlink()


def test_config_relative_buffer_path():
    """Test that relative buffer_file path is resolved correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.properties"
        config_path.write_text("openai_api_key=test\nbuffer_file=my_buffer.json")
        
        loader = ConfigLoader(config_path)
        config = loader.load()
        assert config.buffer_file == Path(tmpdir) / "my_buffer.json"


def test_config_absolute_buffer_path():
    """Test that absolute buffer_file path is preserved."""
    abs_buffer = Path("C:/absolute/path/buffer.json")
    with tempfile.NamedTemporaryFile(mode='w', suffix='.properties', delete=False) as f:
        f.write(f"openai_api_key=test\nbuffer_file={abs_buffer}\n")
        config_path = Path(f.name)
    
    try:
        loader = ConfigLoader(config_path)
        config = loader.load()
        assert config.buffer_file == abs_buffer
    finally:
        config_path.unlink()

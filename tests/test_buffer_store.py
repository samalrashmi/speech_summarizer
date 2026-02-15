"""Tests for buffer store."""
import tempfile
from pathlib import Path
import pytest

from speech_summarizer.buffer_store import JsonFileTranscriptBuffer, TranscriptRecord


def test_buffer_empty_initially():
    """Test that new buffer returns None for empty state."""
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
        buffer_path = Path(f.name)
    
    try:
        buffer_path.unlink()  # Delete so buffer starts fresh
        store = JsonFileTranscriptBuffer(buffer_path)
        assert store.get_current() is None
    finally:
        if buffer_path.exists():
            buffer_path.unlink()


def test_buffer_save_and_retrieve():
    """Test saving and retrieving a transcript."""
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
        buffer_path = Path(f.name)
    
    try:
        buffer_path.unlink()
        store = JsonFileTranscriptBuffer(buffer_path)
        
        record = store.save_current("Hello world", "test")
        assert record.text == "Hello world"
        assert record.source == "test"
        
        retrieved = store.get_current()
        assert retrieved is not None
        assert retrieved.text == "Hello world"
        assert retrieved.source == "test"
    finally:
        if buffer_path.exists():
            buffer_path.unlink()


def test_buffer_maintains_history():
    """Test that multiple saves create history."""
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
        buffer_path = Path(f.name)
    
    try:
        buffer_path.unlink()
        store = JsonFileTranscriptBuffer(buffer_path)
        
        store.save_current("First", "test1")
        store.save_current("Second", "test2")
        store.save_current("Third", "test3")
        
        current = store.get_current()
        assert current is not None
        assert current.text == "Third"
        
        # Check history exists in JSON file
        import json
        data = json.loads(buffer_path.read_text())
        assert "history" in data
        assert len(data["history"]) >= 2  # At least First and Second
    finally:
        if buffer_path.exists():
            buffer_path.unlink()


def test_buffer_overwrites_current():
    """Test that save_current replaces the current entry."""
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
        buffer_path = Path(f.name)
    
    try:
        buffer_path.unlink()
        store = JsonFileTranscriptBuffer(buffer_path)
        
        store.save_current("First", "test1")
        store.save_current("Updated", "test2")
        
        current = store.get_current()
        assert current is not None
        assert current.text == "Updated"
        assert current.source == "test2"
    finally:
        if buffer_path.exists():
            buffer_path.unlink()

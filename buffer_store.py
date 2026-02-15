from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional
import json


@dataclass(frozen=True)
class TranscriptRecord:
    text: str
    source: str
    timestamp: str


class ITranscriptBuffer(ABC):
    """Interface for buffering transcript records."""

    @abstractmethod
    def get_current(self) -> Optional[TranscriptRecord]:
        """Get the current buffered transcript."""
        raise NotImplementedError

    @abstractmethod
    def save_current(self, text: str, source: str) -> Optional[TranscriptRecord]:
        """Save transcript as current, moving previous to history."""
        raise NotImplementedError


class JsonFileTranscriptBuffer(ITranscriptBuffer):
    def __init__(self, path: Path) -> None:
        self._path = path

    def get_current(self) -> Optional[TranscriptRecord]:
        state = self._read_state()
        current = state.get("current")
        if not current:
            return None
        return TranscriptRecord(
            text=current.get("text", ""),
            source=current.get("source", ""),
            timestamp=current.get("timestamp", ""),
        )

    def save_current(self, text: str, source: str) -> Optional[TranscriptRecord]:
        cleaned = text.strip()
        if not cleaned:
            return None
        state = self._read_state()
        current = state.get("current")
        if current:
            state.setdefault("history", []).append(current)
        record = self._build_record(cleaned, source)
        state["current"] = self._record_to_dict(record)
        self._write_state(state)
        return record

    def _read_state(self) -> Dict[str, Any]:
        if not self._path.exists():
            return {"current": None, "history": []}
        try:
            raw = self._path.read_text(encoding="utf-8")
            data = json.loads(raw) if raw.strip() else {}
            return {
                "current": data.get("current"),
                "history": data.get("history", []),
            }
        except (OSError, json.JSONDecodeError):
            return {"current": None, "history": []}

    def _write_state(self, state: Dict[str, Any]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "current": state.get("current"),
            "history": state.get("history", []),
        }
        self._path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    @staticmethod
    def _build_record(text: str, source: str) -> TranscriptRecord:
        timestamp = datetime.now(timezone.utc).isoformat()
        return TranscriptRecord(text=text, source=source, timestamp=timestamp)

    @staticmethod
    def _record_to_dict(record: TranscriptRecord) -> Dict[str, str]:
        return {
            "text": record.text,
            "source": record.source,
            "timestamp": record.timestamp,
        }

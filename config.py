from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from typing import Dict, Optional

from dotenv import load_dotenv


@dataclass(frozen=True)
class AppConfig:
    """Immutable configuration for the speech summarizer application."""

    openai_api_key: str
    transcription_model: str
    chat_model: str
    record_seconds: int
    sample_rate: int
    channels: int
    summary_task: str
    buffer_file: Path
    max_context_tokens: int
    enable_content_filter: bool
    content_filter_strict_mode: bool
    language: Optional[str] = None


class ConfigLoader:
    """Loads configuration from a .properties file."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> AppConfig:
        """Parse properties file and return AppConfig.""",
        # Load .env file from same directory as config.properties
        env_path = self._path.parent / ".env"
        if env_path.exists():
            load_dotenv(env_path)
        
        props = self._read_properties(self._path)
        # Try environment variable first, then config.properties
        api_key = os.getenv("OPENAI_API_KEY") or props.get("openai_api_key") or props.get("apikey") or ""
        buffer_raw = props.get("buffer_file", "buffer.json")
        buffer_path = Path(buffer_raw)
        if not buffer_path.is_absolute():
            buffer_path = self._path.parent / buffer_path
        return AppConfig(
            openai_api_key=api_key,
            transcription_model=props.get("transcription_model", "whisper-1"),
            chat_model=props.get("chat_model", "gpt-4o-mini"),
            record_seconds=int(props.get("record_seconds", "20")),
            sample_rate=int(props.get("sample_rate", "16000")),
            channels=int(props.get("channels", "1")),
            summary_task=props.get(
                "summary_task",
                "Summarize the speech into clear action items and key decisions.",
            ),
            buffer_file=buffer_path,
            max_context_tokens=int(props.get("max_context_tokens", "8000")),
            enable_content_filter=props.get("enable_content_filter", "true").lower() == "true",
            content_filter_strict_mode=props.get("content_filter_strict_mode", "false").lower() == "true",
            language=props.get("language") or None,
        )

    @staticmethod
    def _read_properties(path: Path) -> Dict[str, str]:
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {path}")
        props: Dict[str, str] = {}
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or line.startswith(";"):
                continue
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            props[key.strip()] = value.strip()
        return props

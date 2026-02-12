from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional


@dataclass(frozen=True)
class AppConfig:
    openai_api_key: str
    transcription_model: str
    chat_model: str
    record_seconds: int
    sample_rate: int
    channels: int
    summary_task: str
    language: Optional[str] = None


class ConfigLoader:
    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> AppConfig:
        props = self._read_properties(self._path)
        api_key = props.get("openai_api_key") or props.get("apikey") or ""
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

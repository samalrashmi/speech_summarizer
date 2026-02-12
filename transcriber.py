from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from openai import OpenAI


class ITranscriber(ABC):
    @abstractmethod
    def transcribe(self, audio_path: Path) -> str:
        raise NotImplementedError


class OpenAIWhisperTranscriber(ITranscriber):
    def __init__(
        self,
        client: OpenAI,
        model: str,
        language: Optional[str] = None,
    ) -> None:
        self._client = client
        self._model = model
        self._language = language

    def transcribe(self, audio_path: Path) -> str:
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        kwargs = {}
        if self._language:
            kwargs["language"] = self._language
        with audio_path.open("rb") as audio_file:
            result = self._client.audio.transcriptions.create(
                model=self._model,
                file=audio_file,
                **kwargs,
            )
        return (result.text or "").strip()

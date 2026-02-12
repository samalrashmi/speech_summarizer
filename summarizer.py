from __future__ import annotations

from abc import ABC, abstractmethod

from openai import OpenAI


class ISummarizer(ABC):
    @abstractmethod
    def summarize(self, text: str) -> str:
        raise NotImplementedError


class OpenAIChatSummarizer(ISummarizer):
    def __init__(self, client: OpenAI, model: str, task: str) -> None:
        self._client = client
        self._model = model
        self._task = task

    def summarize(self, text: str) -> str:
        if not text.strip():
            return "No speech detected to summarize."
        system_message = (
            "You are a concise assistant that summarizes speech for a specific task."
        )
        user_message = f"Task: {self._task}\n\nSpeech:\n{text}"
        response = self._client.chat.completions.create(
            model=self._model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message},
            ],
        )
        return (response.choices[0].message.content or "").strip()

from __future__ import annotations

import argparse
from pathlib import Path

from openai import OpenAI

from .app import SpeechSummarizerApp
from .audio_recorder import SoundDeviceRecorder
from .config import ConfigLoader
from .summarizer import OpenAIChatSummarizer
from .transcriber import OpenAIWhisperTranscriber


def build_app(config_path: Path) -> SpeechSummarizerApp:
    config = ConfigLoader(config_path).load()
    if not config.openai_api_key:
        raise ValueError("openai_api_key or apikey must be set in config.properties")

    client = OpenAI(api_key=config.openai_api_key)
    recorder = SoundDeviceRecorder(config.sample_rate, config.channels)
    transcriber = OpenAIWhisperTranscriber(
        client, config.transcription_model, config.language
    )
    summarizer = OpenAIChatSummarizer(client, config.chat_model, config.summary_task)

    return SpeechSummarizerApp(
        recorder=recorder,
        transcriber=transcriber,
        summarizer=summarizer,
        record_seconds=config.record_seconds,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Record microphone audio and summarize it with an LLM."
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(__file__).resolve().parent / "config.properties",
        help="Path to config.properties",
    )
    parser.add_argument(
        "--seconds",
        type=int,
        default=None,
        help="Override recording duration in seconds",
    )
    args = parser.parse_args()

    app = build_app(args.config)
    summary = app.run(args.seconds)
    print(summary)


if __name__ == "__main__":
    main()

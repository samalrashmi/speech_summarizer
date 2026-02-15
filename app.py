from __future__ import annotations

from pathlib import Path
import tempfile

try:
    from .audio_recorder import IAudioRecorder
    from .summarizer import ISummarizer
    from .transcriber import ITranscriber
    from .logger import log_transcript
except ImportError:  # Allows running as a standalone script
    from speech_summarizer.import_helper import setup_package_import
    setup_package_import()
    from speech_summarizer.audio_recorder import IAudioRecorder  # type: ignore
    from speech_summarizer.summarizer import ISummarizer  # type: ignore
    from speech_summarizer.transcriber import ITranscriber  # type: ignore
    from speech_summarizer.logger import log_transcript  # type: ignore


class SpeechSummarizerApp:
    """CLI application for recording audio and generating summaries."""

    def __init__(
        self,
        recorder: IAudioRecorder,
        transcriber: ITranscriber,
        summarizer: ISummarizer,
        record_seconds: int,
    ) -> None:
        self._recorder = recorder
        self._transcriber = transcriber
        self._summarizer = summarizer
        self._record_seconds = record_seconds

    def run(self, seconds: int | None = None) -> str:
        """Record audio, transcribe, log, and return summary."""
        duration = seconds or self._record_seconds
        audio = self._recorder.record(duration)
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_path = Path(temp_file.name)
            self._recorder.save_wav(audio, temp_path)
            transcript = self._transcriber.transcribe(temp_path)
            log_transcript(transcript, source="cli")
            return self._summarizer.summarize(transcript)
        finally:
            if temp_path and temp_path.exists():
                try:
                    temp_path.unlink()
                except OSError:
                    pass

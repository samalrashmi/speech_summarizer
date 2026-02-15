from __future__ import annotations

from functools import lru_cache
from pathlib import Path
import tempfile

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
import uvicorn

from openai import OpenAI

try:
    from .config import ConfigLoader
    from .summarizer import OpenAIChatSummarizer
    from .transcriber import OpenAIWhisperTranscriber
    from .logger import log_transcript
    from .buffer_store import JsonFileTranscriptBuffer
    from .content_filter import EnterpriseContentFilter, PassthroughFilter, IContentFilter
except ImportError:  # Allows running as a standalone script
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from speech_summarizer.config import ConfigLoader  # type: ignore
    from speech_summarizer.summarizer import OpenAIChatSummarizer  # type: ignore
    from speech_summarizer.transcriber import OpenAIWhisperTranscriber  # type: ignore
    from speech_summarizer.logger import log_transcript  # type: ignore
    from speech_summarizer.buffer_store import JsonFileTranscriptBuffer  # type: ignore
    from speech_summarizer.content_filter import EnterpriseContentFilter, PassthroughFilter, IContentFilter  # type: ignore

app = FastAPI(title="Speech Summarizer")


class TextPayload(BaseModel):
    transcript: str
    source: str | None = None


def _load_config_path() -> Path:
    return Path(__file__).resolve().parent / "config.properties"


@lru_cache(maxsize=1)
def _build_services() -> tuple[
    OpenAIWhisperTranscriber, OpenAIChatSummarizer, int, JsonFileTranscriptBuffer, int, IContentFilter
]:
    """Build and cache services (called once per app lifetime)."""
    config = ConfigLoader(_load_config_path()).load()
    if not config.openai_api_key:
        raise ValueError("openai_api_key or apikey must be set in config.properties")
    client = OpenAI(api_key=config.openai_api_key)
    transcriber = OpenAIWhisperTranscriber(
        client, config.transcription_model, config.language
    )
    summarizer = OpenAIChatSummarizer(client, config.chat_model, config.summary_task)
    buffer_store = JsonFileTranscriptBuffer(config.buffer_file)
    max_tokens = config.max_context_tokens
    
    # Initialize content filter
    if config.enable_content_filter:
        content_filter = EnterpriseContentFilter(
            strict_mode=config.content_filter_strict_mode
        )
    else:
        content_filter = PassthroughFilter()
    
    return transcriber, summarizer, config.record_seconds, buffer_store, max_tokens, content_filter


def _truncate_text(text: str, max_tokens: int) -> str:
    """Truncate text to approximately max_tokens (rough estimate: 4 chars per token)."""
    max_chars = max_tokens * 4
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "... [truncated]"


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    _, _, record_seconds, _, _, _ = _build_services()
    template_path = Path(__file__).resolve().parent / "templates" / "index.html"
    html_content = template_path.read_text(encoding="utf-8")
    html_content = html_content.replace("{{record_seconds}}", str(record_seconds))
    return HTMLResponse(content=html_content)


@app.post("/summarize")
async def summarize(file: UploadFile = File(...)) -> JSONResponse:
    try:
        transcriber, summarizer, _, buffer_store, max_tokens, content_filter = _build_services()
        suffix = Path(file.filename or "recording.webm").suffix or ".webm"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temp_file:
            temp_path = Path(temp_file.name)
            content = await file.read()
            temp_file.write(content)
        transcript = transcriber.transcribe(temp_path)
        
        # Apply content filter
        filter_result = content_filter.filter(transcript)
        if not filter_result.is_appropriate:
            log_transcript(f"[FILTERED - {len(filter_result.violations)} violations] {filter_result.original_text}", source="web")
            return JSONResponse({
                "error": "Content contains inappropriate language and cannot be processed.",
                "violations": len(filter_result.violations),
                "filtered_preview": filter_result.filtered_text[:100] + "..."
            }, status_code=400)
        
        # Use filtered text for processing
        processed_transcript = filter_result.filtered_text
        log_transcript(processed_transcript, source="web")
        buffer_store.save_current(processed_transcript, source="web")
        truncated = _truncate_text(processed_transcript, max_tokens)
        summary = summarizer.summarize(truncated)
        return JSONResponse({"summary": summary, "transcript": processed_transcript})
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)
    finally:
        try:
            if "temp_path" in locals() and temp_path.exists():
                temp_path.unlink()
        except OSError:
            pass


@app.post("/summarize-text")
async def summarize_text(payload: TextPayload) -> JSONResponse:
    try:
        _, summarizer, _, buffer_store, max_tokens, content_filter = _build_services()
        transcript = payload.transcript
        source = payload.source or "text"
        
        # Apply content filter
        filter_result = content_filter.filter(transcript)
        if not filter_result.is_appropriate:
            log_transcript(f"[FILTERED - {len(filter_result.violations)} violations] {filter_result.original_text}", source=source)
            return JSONResponse({
                "error": "Content contains inappropriate language and cannot be processed.",
                "violations": len(filter_result.violations),
                "filtered_preview": filter_result.filtered_text[:100] + "..."
            }, status_code=400)
        
        # Use filtered text for processing
        processed_transcript = filter_result.filtered_text
        log_transcript(processed_transcript, source=source)
        buffer_store.save_current(processed_transcript, source=source)
        truncated = _truncate_text(processed_transcript, max_tokens)
        summary = summarizer.summarize(truncated)
        return JSONResponse({"summary": summary, "transcript": processed_transcript})
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)


@app.get("/buffer")
async def get_buffer() -> JSONResponse:
    try:
        _, _, _, buffer_store, _, _ = _build_services()
        current = buffer_store.get_current()
        return JSONResponse({"current": current.__dict__ if current else None})
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)


@app.post("/buffer/re_record")
async def rerecord_buffer(payload: TextPayload) -> JSONResponse:
    try:
        _, _, _, buffer_store, _, content_filter = _build_services()
        
        # Apply content filter
        filter_result = content_filter.filter(payload.transcript)
        if not filter_result.is_appropriate:
            return JSONResponse({
                "error": "Content contains inappropriate language and cannot be saved.",
                "violations": len(filter_result.violations)
            }, status_code=400)
        
        record = buffer_store.save_current(filter_result.filtered_text, payload.source or "text")
        return JSONResponse({"current": record.__dict__ if record else None})
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=500)


def main() -> None:
    uvicorn.run(
        "speech_summarizer.web_app:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
    )


if __name__ == "__main__":
    main()
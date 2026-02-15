# Speech Summarizer - Architecture Documentation

## Context Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         External Systems                        │
│  ┌──────────────┐              ┌─────────────────────────┐     │
│  │   Browser    │              │    OpenAI Platform      │     │
│  │  (User UI)   │              │  • Whisper-1 (STT)      │     │
│  └──────┬───────┘              │  • GPT-4o-mini (LLM)    │     │
│         │                      └───────────▲─────────────┘     │
│         │ HTTP/REST                        │ API Calls         │
└─────────┼──────────────────────────────────┼───────────────────┘
          │                                  │
          ▼                                  │
┌─────────────────────────────────────────────────────────────────┐
│              Speech Summarizer Application                      │
│  ┌──────────────────────────────────────────────────────┐      │
│  │              FastAPI Web Server                       │      │
│  │  • /summarize (audio upload)                         │      │
│  │  • /summarize-text (text input)                      │      │
│  │  • /buffer (transcript storage)                      │      │
│  └──────────────────────────────────────────────────────┘      │
│         │                                                       │
│         ▼                                                       │
│  ┌──────────────────────────────────────────────────────┐      │
│  │           Business Logic Layer                        │      │
│  │  • Content Filter (better_profanity)                 │      │
│  │  • Transcriber (ITranscriber)                        │      │
│  │  • Summarizer (ISummarizer)                          │      │
│  │  • Buffer Store (IBuffer)                            │      │
│  └──────────────────────────────────────────────────────┘      │
│         │                                                       │
│         ▼                                                       │
│  ┌──────────────────────────────────────────────────────┐      │
│  │              Data Layer                               │      │
│  │  • buffer.json (transcripts + history)               │      │
│  │  • speech.log (audit trail)                          │      │
│  │  • .env (API keys)                                   │      │
│  └──────────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────────┘
```

## Component Diagram

```
┌────────────────────────────────────────────────────────────────┐
│                    Presentation Layer                          │
│  ┌──────────────────┐         ┌──────────────────────┐        │
│  │  HTML5 Web UI    │◄────────┤  FastAPI REST API    │        │
│  │  (index.html)    │         │  (web_app.py)        │        │
│  └──────────────────┘         └──────────┬───────────┘        │
└────────────────────────────────────────────┼──────────────────┘
                                             │
┌────────────────────────────────────────────▼──────────────────┐
│                   Application Layer                            │
│  ┌──────────────────────────────────────────────────────┐     │
│  │            Service Builder (Cached)                   │     │
│  │  @lru_cache - Single instance per app lifetime       │     │
│  └───────┬────────────────────────────────┬─────────────┘     │
│          │                                │                    │
│          ▼                                ▼                    │
│  ┌──────────────┐                ┌──────────────────┐         │
│  │ConfigLoader  │                │ SpeechSummarizer │         │
│  │(config.prop) │                │  App (CLI)       │         │
│  └──────────────┘                └──────────────────┘         │
└────────────────────────────────────────────────────────────────┘
                                   │
┌──────────────────────────────────▼─────────────────────────────┐
│                    Business Logic Layer                        │
│                                                                 │
│  ┌──────────────────┐   ┌──────────────────┐                  │
│  │ IContentFilter   │   │  ITranscriber    │                  │
│  │ (Interface)      │   │  (Interface)     │                  │
│  └────────┬─────────┘   └────────┬─────────┘                  │
│           │                      │                             │
│  ┌────────▼─────────┐   ┌────────▼──────────────────┐         │
│  │Enterprise        │   │OpenAIWhisper              │         │
│  │ContentFilter     │   │Transcriber                │         │
│  │(better_profanity)│   │• Audio → Text             │         │
│  └──────────────────┘   │• Whisper-1 Model          │         │
│                         └───────────────────────────┘         │
│                                                                 │
│  ┌──────────────────┐   ┌──────────────────────────┐         │
│  │  ISummarizer     │   │  IBuffer                 │         │
│  │  (Interface)     │   │  (Interface)             │         │
│  └────────┬─────────┘   └────────┬─────────────────┘         │
│           │                      │                             │
│  ┌────────▼──────────────────┐  │                             │
│  │OpenAIChatSummarizer       │  │                             │
│  │• Text → Summary           │  │                             │
│  │• GPT-4o-mini Model        │  │                             │
│  │• Action item extraction   │  │                             │
│  └───────────────────────────┘  │                             │
│                                  │                             │
│                         ┌────────▼─────────────────────┐      │
│                         │JsonFileTranscriptBuffer      │      │
│                         │• Save/retrieve transcripts   │      │
│                         │• History tracking            │      │
│                         └──────────────────────────────┘      │
└────────────────────────────────────────────────────────────────┘
                                   │
┌──────────────────────────────────▼─────────────────────────────┐
│                     External Services                          │
│  ┌─────────────────────────────────────────────────────┐      │
│  │              OpenAI Client                           │      │
│  │  • Whisper API (speech-to-text)                     │      │
│  │  • Chat Completion API (summarization)              │      │
│  └─────────────────────────────────────────────────────┘      │
└────────────────────────────────────────────────────────────────┘
                                   │
┌──────────────────────────────────▼─────────────────────────────┐
│                      Data Layer                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐    │
│  │ buffer.json  │  │ speech.log   │  │  .env            │    │
│  │ (JSON)       │  │ (Rotating)   │  │  (Secrets)       │    │
│  └──────────────┘  └──────────────┘  └──────────────────┘    │
└────────────────────────────────────────────────────────────────┘
```

## Process Flow

### Web Audio Capture Flow
```
User clicks "Start" 
    → Browser MediaRecorder captures audio
    → Live speech recognition displays interim text
    → User clicks "Stop" or auto-stop timer expires
    → WebM audio blob uploaded to /summarize endpoint
    → Server receives audio file
    → Transcriber sends audio to Whisper API
    → Whisper returns transcript text
    → Content filter checks transcript
        • Sanitization mode: Replace profanity with █
        • Strict mode: Reject if violations found
    → Truncate text if exceeds max_context_tokens
    → Summarizer sends to GPT-4o-mini
    → GPT returns structured summary with action items
    → Buffer store saves transcript + metadata
    → Logger writes to speech.log
    → Response sent to browser (transcript + summary)
    → UI displays results
```

### Text Input Flow
```
User pastes text → Submits via /summarize-text endpoint
    → Content filter checks text
    → Truncate if needed
    → Summarizer processes
    → Buffer saves
    → Logger records
    → Response returned
```

### CLI Recording Flow
```
User runs `python main.py`
    → SpeechSummarizerApp.run() called
    → AudioRecorder captures from microphone
    → Audio saved to temp WAV file
    → Transcriber sends to Whisper
    → Logger writes transcript
    → Summarizer processes
    → Summary printed to console
    → Temp file deleted
```

## Data Architecture

### Data Flow Pipeline
```
[Audio Input] → [Transcription] → [Content Filter] → [Truncation] 
    → [Summarization] → [Storage] → [Response]
```

### Data Models

#### Configuration (config.properties)
```
openai_api_key              : API authentication key
record_seconds              : Recording duration (int)
whisper_model               : Transcription model name
chat_model                  : Summarization model name
summary_task                : LLM instruction prompt
buffer_file                 : Path to JSON storage
max_context_tokens          : Token limit for LLM input
enable_content_filter       : Enable/disable filtering (bool)
content_filter_strict_mode  : Rejection vs sanitization (bool)
```

#### Transcript Buffer (buffer.json)
```json
{
  "current_transcript": "string",
  "current_timestamp": "2026-02-15T10:30:00",
  "current_source": "web|cli|api",
  "history": [
    {
      "transcript": "string",
      "timestamp": "ISO-8601",
      "source": "string"
    }
  ]
}
```

#### Filter Result (in-memory)
```python
@dataclass
class FilterResult:
    is_appropriate: bool           # Pass/fail status
    filtered_text: str             # Sanitized text
    violations: List[str]          # Detected bad words
    original_text: str             # Unmodified input
```

### Data Lineage

```
┌─────────────┐
│  Raw Audio  │ (WebM/WAV binary)
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│OpenAI Whisper   │
│Transcription    │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│Content Filter   │ (better_profanity library)
│Validation       │ • Profanity detection
└──────┬──────────┘ • Sanitization/rejection
       │
       ▼
┌─────────────────┐
│Text Truncation  │ (if exceeds token limit)
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│OpenAI GPT       │
│Summarization    │
└──────┬──────────┘
       │
       ├──────────────┐
       ▼              ▼
┌─────────────┐  ┌──────────────┐
│buffer.json  │  │ speech.log   │ (audit trail)
│(persistent) │  │(rotating log)│
└─────────────┘  └──────────────┘
       │
       ▼
┌─────────────┐
│HTTP Response│ (to client)
└─────────────┘
```

### Storage Specifications

| File | Format | Location | Purpose | Retention | Git |
|------|--------|----------|---------|-----------|-----|
| **buffer.json** | JSON | `speech_summarizer/` | Current + historical transcripts | Indefinite | Ignored |
| **speech.log** | Text | `speech_summarizer/` | Audit trail | 1MB + 3 backups | Ignored |
| **.env** | Key=Value | `speech_summarizer/` | API keys | N/A | Ignored |

## Security Architecture

### 1. API Key Protection

**Threat**: Exposure of OpenAI API keys leading to unauthorized access

**Mitigation**:
- API keys stored in `.env` file (excluded from git via `.gitignore`)
- Environment variables loaded via `python-dotenv` at runtime
- No API keys in code, logs, or responses
- `.env.example` template provided with placeholder values

**Implementation**:
```python
# config.py
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
```

### 2. Content Filtering

**Threat**: Inappropriate language violating corporate standards

**Mitigation**:
- `better_profanity` library with 1000+ word blocklist
- **Sanitization Mode** (default): Replaces violations with █, continues processing
- **Strict Mode**: Rejects request with HTTP 400 if violations detected
- Custom word lists for organization-specific terms
- All violations logged to `speech.log` for audit

**Implementation**:
```python
# content_filter.py
from better_profanity import profanity

class EnterpriseContentFilter:
    def filter(self, text: str) -> FilterResult:
        if profanity.contains_profanity(text):
            violations = [w for w in text.split() 
                         if profanity.contains_profanity(w)]
            censored = profanity.censor(text, '█')
            return FilterResult(
                is_appropriate=False,
                filtered_text=censored,
                violations=violations,
                original_text=text
            )
        return FilterResult(is_appropriate=True, ...)
```

**Configuration**:
```properties
enable_content_filter=true           # Enable filtering
content_filter_strict_mode=false     # Sanitize vs reject
```

**Audit Trail**:
```python
if not filter_result.is_appropriate:
    logger.warning(f"Content filter: {len(violations)} violations")
```

### 3. Input Validation

**Threat**: Malicious input causing crashes or unexpected behavior

**Mitigation**:
- Pydantic models validate all JSON payloads
- File upload size limits enforced by FastAPI
- Audio format validation (file extension check)
- Text length truncation to `max_context_tokens`
- Empty string handling in all processors

**Implementation**:
```python
class TextPayload(BaseModel):
    transcript: str
    source: str | None = None

def _truncate_text(text: str, max_tokens: int) -> str:
    max_chars = max_tokens * 4
    if len(text) > max_chars:
        return text[:max_chars] + "\n\n... [truncated]"
    return text
```

### 4. Audit Logging

**Threat**: Inability to trace actions or detect suspicious activity

**Mitigation**:
- All transcriptions logged with timestamp and source
- Rotating file handler (1MB limit, 3 backups)
- Content filter violations logged
- Log files excluded from version control

**Implementation**:
```python
logger = logging.getLogger("speech_summarizer")
handler = RotatingFileHandler("speech.log", maxBytes=1_000_000, backupCount=3)
logger.addHandler(handler)
```

### 5. Data Privacy

**Threat**: Sensitive conversation data exposure

**Mitigation**:
- All local files excluded from git
- No transcript data sent to external services except OpenAI
- OpenAI data usage policy: Data not used for model training
- Transcripts stored locally only (no cloud database)

**Production Recommendations**:
- Implement data retention policies (auto-delete old transcripts)
- Encrypt buffer.json at rest
- Use HTTPS in production (reverse proxy with TLS)
- Restrict network access (IP whitelisting)
- Consider OpenAI enterprise tier for HIPAA/SOC2 compliance

## Design Principles

### SOLID Architecture
- **Single Responsibility**: Each class has one reason to change
- **Open/Closed**: Interfaces allow extension without modification
- **Liskov Substitution**: PassthroughFilter can replace EnterpriseContentFilter
- **Interface Segregation**: Small, focused interfaces
- **Dependency Inversion**: High-level modules depend on abstractions

### Caching Strategy
- Service builder cached via `@lru_cache(maxsize=1)`
- OpenAI clients instantiated once per application lifetime
- Thread-safe for single-process deployments

### Error Handling
- FastAPI automatic JSON error responses
- Temporary files cleaned up in finally blocks
- Missing API keys raise ValueError at startup (fail-fast)
- Content filter violations return HTTP 400 with details

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Web Framework** | FastAPI 0.110+ | REST API with async support |
| **ASGI Server** | Uvicorn 0.29+ | High-performance async server |
| **AI Services** | OpenAI SDK 1.40+ | Whisper + GPT models |
| **Content Filter** | better-profanity 0.7+ | Profanity detection |
| **Config** | python-dotenv 1.0+ | Environment variables |
| **Validation** | Pydantic 2.0+ | Data model validation |
| **Audio (CLI)** | sounddevice, scipy | Microphone capture |
| **Testing** | pytest 8.1+ | Unit test framework |
| **Frontend** | HTML5, JavaScript | Browser UI with MediaRecorder |

---

**Version**: 1.0  
**Last Updated**: February 15, 2026  
**Status**: Production Ready

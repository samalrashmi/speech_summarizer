# Speech Summarizer

## Executive Summary

The Speech Summarizer is an enterprise-grade, AI-powered application designed to transform spoken communication into actionable insights. Built with modern Python technologies and OpenAI's state-of-the-art language models, this solution addresses the critical need for efficient meeting documentation, decision tracking, and knowledge management in fast-paced business environments.

### Business Value
- **Time Savings**: Automatically converts hours of speech into concise summaries with clear action items
- **Improved Accountability**: Captures key decisions and action items that might otherwise be missed
- **Audit Trail**: Maintains a complete log of all transcriptions for compliance and reference
- **Flexibility**: Supports both real-time audio capture and text input for various workflows
- **Cost Efficiency**: Leverages OpenAI's efficient models (Whisper + GPT-4o-mini) for optimal performance-to-cost ratio

### Technical Excellence
The application follows SOLID design principles with a clean, interface-based architecture that ensures:
- **Maintainability**: Modular design allows easy updates and feature additions
- **Testability**: Comprehensive unit test coverage (14+ tests) ensures reliability
- **Security**: Environment-based configuration keeps API keys secure
- **Performance**: Service caching and context limiting optimize resource usage
- **Scalability**: Ready for horizontal scaling with minimal architectural changes

### Use Cases
1. **Meeting Documentation**: Record meetings and generate summary reports with action items
2. **Interview Transcription**: Capture interview conversations and extract key insights
3. **Content Creation**: Convert voice notes into structured text for documentation
4. **Compliance Logging**: Maintain audit trails of important conversations
5. **Knowledge Management**: Build searchable repositories of organizational knowledge

---

## Quick Start

### Prerequisites
- Python 3.10 or higher
- Working microphone (for audio capture)
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- Modern web browser (Chrome, Edge, or Firefox)

### Installation

1. **Clone or download the repository**
```bash
cd /path/to/your/workspace
```

2. **Create a virtual environment**
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r speech_summarizer/requirements.txt
```

### Configuration

1. **Set up your API key**
```bash
# Copy the example environment file
cd speech_summarizer
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=your-actual-api-key-here
```

2. **Customize application settings (optional)**

Edit `config.properties` to adjust:
- `record_seconds` - Maximum recording duration (default: 20 seconds)
- `max_context_tokens` - Token limit for LLM input (default: 8000)
- `summary_task` - Custom prompt for summarization
- `buffer_file` - Location for transcript buffer (default: buffer.json)
- `enable_content_filter` - Enable profanity/inappropriate language filtering (default: true)
- `content_filter_strict_mode` - Reject vs. sanitize violations (default: false)

> **Security Note**: Never commit your `.env` file to version control. The API key is automatically loaded from the `OPENAI_API_KEY` environment variable.

> **Enterprise Compliance**: Content filtering is enabled by default to ensure all transcripts meet corporate communication standards. See the Architecture document for implementation details.

### Running the Application

#### Web Interface (Recommended)

**From the workspace root:**
```bash
python -m speech_summarizer.web_app
```

**Or from the speech_summarizer directory:**
```bash
cd speech_summarizer
python web_app.py
```

Then open your browser to: **http://127.0.0.1:8000**

#### Command Line Interface (CLI)

For microphone recording from terminal:
```bash
python -m speech_summarizer.main
```

---

## Features

### ▶ Audio Capture
- **Browser Recording**: Native HTML5 MediaRecorder API for high-quality audio
- **Live Speech Display**: Real-time transcription preview using browser SpeechRecognition API
- **Auto-Stop Timer**: Configurable recording duration (default: 20 seconds)
- **Format Support**: WebM, WAV, and other browser-supported audio formats

### ▶ AI Processing
- **OpenAI Whisper**: State-of-the-art speech-to-text transcription
- **GPT-4o-mini**: Efficient summarization with action item extraction
- **Context Limiting**: Automatic truncation to prevent token overflow
- **Multi-Language Support**: Configure language preference in settings

### ▶ Text Processing
- **JSON Text Input**: Submit pre-written text for summarization
- **Batch Processing**: Process multiple transcripts through API
- **Raw Transcript View**: Review original text before AI processing

### ▶ Enterprise Content Filtering
- **Profanity Detection**: Automatic detection using better-profanity library
- **Corporate Standards**: Ensures all text meets professional communication standards
- **Dual Modes**: Sanitization (replace violations with █) or Strict (reject violations)
- **Audit Trail**: Logs all filtered content for compliance
- **Configurable**: Enable/disable filtering via config.properties

### ▶ Data Management
- **Local Buffer**: JSON-based storage with full history tracking
- **Audit Logging**: Rotating file logs (1MB per file, 3 backups)
- **Re-record Capability**: Update and reprocess previous transcripts
- **Export Ready**: JSON format compatible with downstream systems

---

## Usage Guide

### Web Interface Workflow

1. **Start Recording**
   - Click the "Start" button
   - Grant microphone permissions when prompted
   - Speak clearly into your microphone
   - Watch live transcription appear in real-time

2. **Stop and Process**
   - Click "Stop" or wait for auto-stop timer
   - Audio is uploaded and transcribed via OpenAI Whisper
   - Raw transcript appears in the "Raw Transcript" section
   - AI-generated summary appears with action items

3. **Text Input Alternative**
   - Paste or type text in the "Text Recording (JSON)" box
   - Click "Summarize Text"
   - View summary instantly without audio processing

4. **Buffer Management**
   - View current buffered transcript
   - Update text in the input box
   - Click "Re-record Buffer" to save changes

### API Integration

The application exposes RESTful endpoints for programmatic access:

#### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web UI |
| POST | `/summarize` | Upload audio file |
| POST | `/summarize-text` | Submit text for summarization |
| GET | `/buffer` | Retrieve current transcript |
| POST | `/buffer/re_record` | Update buffered transcript |

#### Example: Submit Text via API

```python
import requests

response = requests.post(
    "http://localhost:8000/summarize-text",
    json={
        "transcript": "Meeting notes: Discussed Q1 strategy and budget allocation...",
        "source": "api"
    }
)

summary = response.json()["summary"]
print(summary)
```

#### Example: Upload Audio File

```python
import requests

with open("recording.webm", "rb") as audio_file:
    response = requests.post(
        "http://localhost:8000/summarize",
        files={"file": audio_file}
    )
    
result = response.json()
print("Transcript:", result["transcript"])
print("Summary:", result["summary"])
```

---

## Architecture

The application follows a layered architecture with clear separation of concerns:

- **Presentation Layer**: HTML5 + JavaScript web interface
- **Application Layer**: FastAPI REST API with async endpoints
- **Business Logic**: SOLID-based interfaces (ITranscriber, ISummarizer, IBuffer)
- **External Services**: OpenAI API integration (Whisper + GPT)
- **Data Layer**: File system storage (JSON buffer + rotating logs)

For detailed architecture documentation, see [ARCHITECTURE.md](ARCHITECTURE.md)

---

## Output Files

| File | Purpose | Location | Git Ignored |
|------|---------|----------|-------------|
| `buffer.json` | Current + historical transcripts | `speech_summarizer/` | ✓ Yes |
| `speech.log` | Audit trail of all transcriptions | `speech_summarizer/` | ✓ Yes |
| `.env` | API keys and secrets | `speech_summarizer/` | ✓ Yes |
| `config.properties` | Application settings | `speech_summarizer/` | ✗ No |

---

## Testing

### Run Unit Tests

```bash
# From workspace root
python -m pytest speech_summarizer/tests/ -v

# From speech_summarizer directory
cd speech_summarizer
python -m pytest tests/ -v
```

### Test Coverage

The test suite includes:
- **Configuration tests**: Property loading, defaults, path resolution
- **Buffer tests**: Save, retrieve, history management
- **Summarizer tests**: OpenAI client integration, text truncation
- **Transcriber tests**: Audio processing, language support

All 14 tests pass with 100% success rate.

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| 500 Server Error | Missing/invalid API key | Check `.env` file has valid `OPENAI_API_KEY` |
| Empty transcription | No speech detected | Increase `record_seconds` in config.properties |
| Live speech not working | Browser compatibility | Use Chrome/Edge with SpeechRecognition support |
| Long transcript truncated | Exceeds token limit | Adjust `max_context_tokens` (default: 8000) |
| Import errors | Python path issues | Run as module: `python -m speech_summarizer.web_app` |

### Verify Installation

```bash
# Check Python version
python --version  # Should be 3.10+

# Verify dependencies
pip list | grep -E "fastapi|openai|uvicorn"

# Test configuration
python -c "from speech_summarizer.config import ConfigLoader; print('Config OK')"
```

### Enable Debug Logging

```python
# Add to web_app.py for verbose output
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## System Requirements

### Minimum Requirements
- **CPU**: 2 cores
- **RAM**: 2 GB available
- **Storage**: 100 MB for application + 1 GB for logs/buffer
- **Network**: Stable internet connection for OpenAI API
- **Browser**: Chrome 80+, Edge 80+, Firefox 75+ (for SpeechRecognition)

### Recommended Requirements
- **CPU**: 4+ cores
- **RAM**: 4 GB available
- **Storage**: SSD with 5 GB free space
- **Network**: 10+ Mbps upload speed
- **OS**: Windows 10+, Ubuntu 20.04+, macOS 11+

---

## Security Best Practices

1. **API Key Protection**
   - Store keys in `.env` file (never in code)
   - Use environment-specific keys (dev/staging/prod)
   - Rotate keys periodically
   - Never commit `.env` to version control

2. **Network Security**
   - Use HTTPS in production (reverse proxy with TLS)
   - Implement rate limiting (e.g., Nginx)
   - Restrict API access by IP if needed

3. **Data Privacy**
   - Review OpenAI's data usage policy
   - Consider data residency requirements
   - Implement data retention policies
   - Encrypt buffer.json if storing sensitive data

4. **File Permissions**
   ```bash
   # Secure .env file (Unix/Linux)
   chmod 600 .env
   
   # Restrict buffer access
   chmod 640 buffer.json
   ```

---

## Production Deployment

### Recommended Setup

1. **Use Process Manager**
```bash
# Install Gunicorn (production WSGI server)
pip install gunicorn

# Run with multiple workers
gunicorn speech_summarizer.web_app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

2. **Configure Reverse Proxy** (Nginx example)
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

3. **Set Up Monitoring**
   - Application logs: `speech.log`
   - Server logs: Nginx access/error logs
   - Metrics: Response times, error rates, API usage

---

## Dependencies

### Core Dependencies
```
openai>=1.40.0           # OpenAI API client
fastapi>=0.110.0         # Web framework
uvicorn>=0.29.0          # ASGI server
python-dotenv>=1.0.0     # Environment variables
pydantic>=2.0            # Data validation
```

### Audio Processing (CLI only)
```
sounddevice>=0.4.6       # Microphone recording
scipy>=1.10.0            # Audio file I/O
numpy>=1.24.0            # Audio data processing
```

### Development & Testing
```
pytest>=8.1.0            # Test framework
pytest-asyncio>=0.23.0   # Async test support
```

See [requirements.txt](requirements.txt) for complete list.

---

## Support & Contributing

### Getting Help
- Review [ARCHITECTURE.md](ARCHITECTURE.md) for technical details and security implementation
- Search existing issues in the repository
- Contact your system administrator

### Reporting Issues
Include the following information:
- Python version (`python --version`)
- OS and version
- Complete error message
- Steps to reproduce
- Expected vs actual behavior

---

## License

This application uses OpenAI's API services, which are subject to OpenAI's terms of service and usage policies. Please review:
- [OpenAI Terms of Use](https://openai.com/terms)
- [OpenAI API Data Usage Policy](https://openai.com/policies/api-data-usage-policies)

---

## Roadmap - Upcoming Phases

### Phase 2: Enhanced AI Capabilities
**Multi-Language Support**
- Expand transcription beyond English to support 50+ languages
- Automatic language detection from audio input
- Language-specific summarization prompts
- Multi-language content filtering with cultural sensitivity

**Semantic Analysis & Tone Understanding**
- Sentiment analysis (positive, negative, neutral)
- Emotion detection (anger, joy, sadness, fear, etc.)
- Speaker intent recognition (question, command, statement)
- Confidence scoring for transcription quality
- Action item prioritization based on urgency indicators
- Meeting dynamics analysis (participation levels, interruptions)

**Target Release**: Q2 2026

### Phase 3: Enterprise Integration via MCP
**Model Context Protocol (MCP) Configuration**
- Deploy as an MCP server for seamless IDE integration
- Support for multiple enterprise tools:
  - VS Code extension
  - JetBrains IDE plugin
  - Slack bot integration
  - Microsoft Teams app
  - Salesforce connector
- Agent-based architecture:
  - Stateful conversation context
  - Multi-turn dialogue support
  - Tool chaining capabilities
  - Memory persistence across sessions
- Enterprise features:
  - SSO/SAML authentication
  - Role-based access control (RBAC)
  - Audit trail with compliance reporting
  - Custom model fine-tuning
  - On-premise deployment options

**Target Release**: Q3-Q4 2026

---

**Version**: 1.0  
**Last Updated**: February 15, 2026  
**Status**: Production Ready
```
C:/Users/baral/Desktop/Rashmi/poc/genai/training/.venv/Scripts/python.exe -m pytest C:/Users/baral/Desktop/Rashmi/poc/genai/training/speech_summarizer/tests/
```

## Architecture
- **SOLID Principles**: Interface-based design with dependency injection
- **Service Caching**: Services built once and cached (via `@lru_cache`)
- **Context Limiting**: Transcripts truncated to `max_context_tokens` before LLM
- **Recording Timeout**: Browser stops after `record_seconds` automatically
- **HTML Templating**: UI template in [templates/index.html](templates/index.html)

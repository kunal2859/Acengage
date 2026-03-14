# Agentic AI Exit Interview System

An automated, speech-enabled AI assistant that conducts structured exit interviews with employees, capturing feedback and generating actionable insights.

## Features
- **Voice-Driven**: Integrated TTS (`edge-tts`) and STT (`faster-whisper`).
- **Dynamic Listening**: Automatically detects silence to stop recording, making conversation feel natural.
- **Agentic reasoning**: Powered by Google Gemini to ask relevant follow-up questions.
- **Structured Data**: Exports transcripts, high-level summaries, and JSON reports.

## Project Structure
- `app/`: Contains the core logic.
    - `main.py`: Interview orchestrator.
    - `agent.py`: LangChain-based reasoning.
    - `audio.py`: STT/TTS and silence detection.
    - `storage.py`: Data persistence.
- `interviews/`: Directory where interview results are saved.
- `.env`: Environment configuration for API keys.
- `ARCHITECTURE.md`: Detailed technical deep-dive.
- `SAMPLE_OUTPUT.md`: Examples of transcripts and summaries.

## Getting Started

### 1. Prerequisites
Ensure you have [uv](https://docs.astral.sh/uv/) installed.

### 2. Configuration
Create a `.env` file in the root directory:
```bash
GOOGLE_API_KEY=your_gemini_api_key
```

### 3. Installation
Sync dependencies:
```bash
uv sync
```

### 4. Run the Interview
```bash
uv run app/main.py
```

## Documentation
- [Architecture Details](ARCHITECTURE.md)
- [Sample Output](SAMPLE_OUTPUT.md)

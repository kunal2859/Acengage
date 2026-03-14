# System Architecture

The Agentic AI Exit Interview system is designed with a modular architecture to separate concerns between audio processing, agent reasoning, and data persistence.

## Component Overview

### 1. Orchestrator (`app/main.py`)
The central hub that manages the interview lifecycle. It:
- Initializes the sub-modules.
- Controls the interview loop.
- Interleaves AI speech with user listening.
- Triggers post-interview processing (summarization and storage).

### 2. Conversation Agent (`app/agent.py`)
Powered by **LangChain** and **Google Gemini 2.5 Flash**. It handles:
- **Reasoning**: Determines if a follow-up question is needed based on the depth of the employee's response.
- **Transition**: Sequentially asks 5-6 predefined structured questions.
- **Summarization**: Generates a high-level insight report after the interview ends.
- **Data Structuring**: Extracts key points into JSON format.

### 3. Audio Engine (`app/audio.py`)
Handles all voice-related tasks:
- **TTS (Text-to-Speech)**: Uses `edge-tts` for natural-sounding, high-quality audio responses.
- **STT (Speech-to-Text)**: Uses `faster-whisper` (base model) for light-weight, high-speed local transcription.
- **VAD (Voice Activity Detection)**: Real-time RMS volume monitoring that stops recording automatically after a configurable period of silence (default 5s).

### 4. Storage & Persistence (`app/storage.py`)
- **JSON Logs**: Saves the full structured response including the transcript.
- **Text Summaries**: Saves the AI-generated insight report.

## Data Flow
1. **Audio In** -> `audio.py` (VAD) -> `audio.py` (STT) -> **Text Response**.
2. **Text Response** -> `agent.py` (Gemini) -> **Next Question**.
3. **Next Question** -> `audio.py` (TTS) -> **Audio Out**.

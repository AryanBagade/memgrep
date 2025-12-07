# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

JARVIS is an AI-powered investor due diligence assistant for real-time startup pitch meetings. It uses Ray-Ban Meta glasses to stream video/audio, analyzes conversations with Deepgram (STT) and Hume.AI (emotions), and provides real-time insights via Grok LLM with tool calling.

## Repository Structure

- **`backend/`** - FastAPI Python microservice
- **`app_client/CameraAccess/`** - Android Kotlin app for Ray-Ban Meta glasses integration
- **`system-prompt.md`** - LLM system prompt for JARVIS real-time behavior

## Backend Commands

All commands run from the `backend/` directory:

```bash
# Install dependencies
uv sync --dev

# Run development server
make run                    # uvicorn with hot-reload on port 8000

# Code quality
make check                  # pyrefly type-check → ruff fix → ruff lint
make format                 # ruff format + fix

# Testing
make test                   # incremental tests with testmon
make test MODE=full         # full pytest with coverage
make smoke                  # verify app imports correctly

# Database migrations (use Alembic auto-detect, don't manually create files)
make migrate                # alembic upgrade head
```

## Android Client Commands

From `app_client/CameraAccess/`:

```bash
./gradlew build             # Build the app
./gradlew assembleDebug     # Build debug APK
```

## Architecture

### Backend (FastAPI)

- **ORM**: SQLModel with async PostgreSQL (psycopg)
- **Logging**: Loguru with Sentry integration
- **API versioning**: Routes under `/api/v1/`
- **Type checking**: pyrefly (strict mode)
- **Linting**: ruff with Google-style docstrings
- **Models**: `app/models.py` is auto-generated via sqlacodegen - do not edit manually

### Android Client (Kotlin)

- **SDK**: Meta Wearables Device Access Toolkit (`mwdat-core`, `mwdat-camera`)
- **UI**: Jetpack Compose with Material3
- **Networking**: OkHttp + Retrofit for server communication
- **Min SDK**: 31 (Android 12+)

### Real-Time Meeting Flow

1. Android streams audio (24kHz PCM) + video (24 FPS JPEG) via WebSocket
2. Backend processes in parallel: Deepgram STT + Hume.AI emotions
3. Context aggregator feeds Grok LLM every 3 seconds
4. LLM uses 5 tools: `web_search`, `speak_and_guide`, `portfolio_match`, `whatsapp_alert`, `flag_collector`
5. Results stream back to Android for dashboard updates

### Post-Meeting

Separate `POST /generate-report` endpoint generates comprehensive markdown report from collected flags and transcript.

## Key External APIs

- **Deepgram Nova-3**: Real-time STT with speaker diarization
- **Hume.AI**: Emotion analysis (facial expressions + prosody)
- **Grok (xAI)**: LLM for real-time analysis and report generation
- **Mem0**: Vector storage for portfolio matching
- **Baileys**: WhatsApp alerts

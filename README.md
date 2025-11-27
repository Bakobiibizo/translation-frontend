# Translation Frontend

FastAPI + HTMX translation frontend that interfaces with a remote translation service. Supports speech-to-text, text-to-speech, speech-to-speech, and text-to-text translation across 90+ languages.

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) package manager
- ffmpeg (for audio processing)

## Setup

```bash
git clone https://github.com/Agent-Artificial/translation-frontend.git
cd translation-frontend
uv sync --all-extras
```

## Configuration

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

| Variable | Description | Required |
|----------|-------------|----------|
| `TRANSLATION_SERVICE_URL` | Base URL for translation API | Yes |
| `HOST` | Server host | No (default: `0.0.0.0`) |
| `PORT` | Server port | No (default: `8000`) |

## Running

```bash
uv run fastapi dev frontend/main.py
```

## Testing

```bash
uv run pytest -v
```

## Linting

```bash
uv run ruff check frontend/
uv run ruff format frontend/
```

## Docker

```bash
docker build . -t agent-artificial/translation-frontend:dev
docker run -p 8000:8000 -e TRANSLATION_SERVICE_URL=https://your-service.com agent-artificial/translation-frontend:dev
```
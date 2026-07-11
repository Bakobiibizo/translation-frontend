# Translation Frontend

A responsive, accessible text and audio interface for [`dev-translator`](https://github.com/Bakobiibizo/dev-translator). The server-side proxy keeps translator credentials out of browsers and does not persist submitted content.

## Run

Start `dev-translator` on port 7104, then:

```bash
poetry install
TRANSLATOR_API_URL=http://localhost:7104 poetry run uvicorn frontend.main:app --reload
```

Open <http://localhost:8000>. For an authenticated translator, set `TRANSLATOR_API_KEY`. Configure request duration with `TRANSLATOR_TIMEOUT_SECONDS` and upload size with `MAX_UPLOAD_BYTES` (25 MiB by default).

Docker deployment:

```bash
TRANSLATOR_API_URL=http://host.docker.internal:7104 docker compose up --build
```

## API bridge

- `GET /health` checks this frontend.
- `GET /api/ready` relays translator readiness.
- `POST /api/translate/text` accepts `text`, `source_lang`, and `target_lang` forms.
- `POST /api/translate/audio` accepts a `file` plus language forms.

The browser sends content to this frontend; it is streamed onward to the configured translator and is never written to disk. Deploy behind TLS when handling microphone recordings. Restrict network access to the upstream translator.

## Quality

```bash
poetry run pytest
docker build -t translation-frontend .
```

This repository was originally forked from Agent-Artificial and is now independently maintained by Bakobiibizo for the `dev-translator` contract.

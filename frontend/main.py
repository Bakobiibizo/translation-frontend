import os
from pathlib import Path

import httpx
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

ROOT = Path(__file__).resolve().parents[1]
templates = Jinja2Templates(directory=ROOT / "templates")


def create_app(client: httpx.AsyncClient | None = None) -> FastAPI:
    app = FastAPI(title="Translation Frontend", version="1.0.0")
    app.state.client = client

    def headers() -> dict[str, str]:
        token = os.getenv("TRANSLATOR_API_KEY", "")
        return {"Authorization": f"Bearer {token}"} if token else {}

    async def upstream() -> httpx.AsyncClient:
        if app.state.client is None:
            app.state.client = httpx.AsyncClient(
                base_url=os.getenv("TRANSLATOR_API_URL", "http://localhost:7104").rstrip("/"),
                timeout=float(os.getenv("TRANSLATOR_TIMEOUT_SECONDS", "120")),
            )
        return app.state.client

    async def relay(response: httpx.Response) -> dict:
        if response.is_success:
            return response.json()
        try:
            detail = response.json().get("detail", "Translation failed")
        except ValueError:
            detail = "Translation service returned an invalid response"
        raise HTTPException(status_code=502 if response.status_code >= 500 else response.status_code, detail=detail)

    @app.get("/", response_class=HTMLResponse)
    async def index(request: Request):
        return templates.TemplateResponse(request=request, name="main.html")

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}

    @app.get("/api/ready")
    async def ready() -> dict:
        try:
            response = await (await upstream()).get("/ready", headers=headers())
            return await relay(response)
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail="Translation service unavailable") from exc

    @app.post("/api/translate/text")
    async def translate_text(text: str = Form(...), source_lang: str = Form("eng"), target_lang: str = Form(...)) -> dict:
        if not text.strip():
            raise HTTPException(status_code=422, detail="Enter text to translate")
        try:
            response = await (await upstream()).post(
                "/translate", json={"text": text, "source_lang": source_lang, "target_lang": target_lang}, headers=headers()
            )
            return await relay(response)
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail="Translation service unavailable") from exc

    @app.post("/api/translate/audio")
    async def translate_audio(file: UploadFile = File(...), source_lang: str = Form("eng"), target_lang: str = Form(...)) -> dict:
        limit = int(os.getenv("MAX_UPLOAD_BYTES", str(25 * 1024 * 1024)))
        content = await file.read(limit + 1)
        if len(content) > limit:
            raise HTTPException(status_code=413, detail="Audio file is too large")
        if not content:
            raise HTTPException(status_code=422, detail="Choose an audio file")
        try:
            response = await (await upstream()).post(
                "/translate/audio",
                params={"source_lang": source_lang, "target_lang": target_lang},
                files={"file": (file.filename or "audio", content, file.content_type or "application/octet-stream")},
                headers=headers(),
            )
            return await relay(response)
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail="Translation service unavailable") from exc

    @app.on_event("shutdown")
    async def shutdown() -> None:
        if app.state.client is not None:
            await app.state.client.aclose()

    return app


app = create_app()

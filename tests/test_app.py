import httpx
import pytest

from frontend.main import create_app


@pytest.fixture
def upstream():
    async def handler(request: httpx.Request):
        if request.url.path == "/ready":
            return httpx.Response(200, json={"status": "ready"})
        if request.url.path == "/translate":
            assert request.headers.get("authorization") == "Bearer secret"
            return httpx.Response(200, json={"text": "bonjour"})
        if request.url.path == "/translate/audio":
            assert b'filename="voice.wav"' in request.content
            return httpx.Response(200, json={"text": "hello"})
        return httpx.Response(404)
    return httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://translator")


@pytest.mark.asyncio
async def test_page_and_health(upstream):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app(upstream)), base_url="http://test") as client:
        assert (await client.get("/health")).json() == {"status": "ok"}
        page = await client.get("/")
        assert page.status_code == 200
        assert "Seamless Translator" in page.text


@pytest.mark.asyncio
async def test_text_and_audio_proxy(upstream, monkeypatch):
    monkeypatch.setenv("TRANSLATOR_API_KEY", "secret")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app(upstream)), base_url="http://test") as client:
        text = await client.post("/api/translate/text", data={"text": "hello", "source_lang": "eng", "target_lang": "fra"})
        assert text.json() == {"text": "bonjour"}
        audio = await client.post("/api/translate/audio", data={"target_lang": "eng"}, files={"file": ("voice.wav", b"RIFFdata", "audio/wav")})
        assert audio.json() == {"text": "hello"}


@pytest.mark.asyncio
async def test_validation(upstream):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app(upstream)), base_url="http://test") as client:
        assert (await client.post("/api/translate/text", data={"text": " ", "target_lang": "fra"})).status_code == 422

import os

import pytest
from httpx import ASGITransport, AsyncClient

os.environ["TRANSLATION_SERVICE_URL"] = "http://test-service.example.com"

from frontend.main import app


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.mark.asyncio
async def test_index_page(client: AsyncClient):
    """Test that the main page loads successfully."""
    response = await client.get("/")
    assert response.status_code == 200
    assert "Transcription Subtensor" in response.text


@pytest.mark.asyncio
async def test_languages_endpoint(client: AsyncClient):
    """Test that the languages endpoint returns language options."""
    response = await client.get("/languages")
    assert response.status_code == 200
    data = response.json()
    assert "target_languages" in data
    assert "English" in data["target_languages"]
    assert "Spanish" in data["target_languages"]


@pytest.mark.asyncio
async def test_input_mode_options_text(client: AsyncClient):
    """Test that input mode options endpoint returns text input."""
    response = await client.get("/inputModeOptions?inputModeOptions=text")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_input_mode_options_audio(client: AsyncClient):
    """Test that input mode options endpoint returns audio input."""
    response = await client.get("/inputModeOptions?inputModeOptions=audio")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_output_mode_options_text(client: AsyncClient):
    """Test that output mode options endpoint returns text output."""
    response = await client.get("/outputModeOptions?outputModeOptions=text")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_output_mode_options_audio(client: AsyncClient):
    """Test that output mode options endpoint returns audio output."""
    response = await client.get("/outputModeOptions?outputModeOptions=audio")
    assert response.status_code == 200
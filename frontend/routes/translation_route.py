import requests
from fastapi import APIRouter, Form, HTTPException, Request, UploadFile
from fastapi.templating import Jinja2Templates
from loguru import logger

from ..config import get_translation_service_url
from .process_audio import process_audio_request, process_audio_response
from .process_text import process_text_request, process_text_response

templates = Jinja2Templates(directory="templates")

router = APIRouter()


@router.post("/translate")
async def get_translate(
    request: Request,
    textInputArea: str | None = Form(default=None),
    audioData: UploadFile | None = None,
    inputModeOptions: str = Form(default=None),
    outputModeOptions: str = Form(...),
    sourceLanguageOptions: str = Form(...),
    targetLanguageOptions: str = Form(...),
):
    logger.debug(
        f"Received form data: textInputArea={textInputArea}, "
        f"inputModeOptions={inputModeOptions}, outputModeOptions={outputModeOptions}, "
        f"sourceLanguageOptions={sourceLanguageOptions}, "
        f"targetLanguageOptions={targetLanguageOptions}"
    )
    task_string = ""

    if not inputModeOptions:
        if outputModeOptions == "text":
            task_string = "speech2text"
        elif outputModeOptions == "audio":
            task_string = "speech2speech"
    elif inputModeOptions == "audio":
        if outputModeOptions == "audio":
            task_string = "speech2speech"
        elif outputModeOptions == "text":
            task_string = "speech2text"
    elif inputModeOptions == "text":
        if outputModeOptions == "text":
            task_string = "text2text"
        elif outputModeOptions == "audio":
            task_string = "text2speech"

    logger.debug(f"task_string: {task_string}")
    data_request = None
    if task_string.startswith("speech"):
        if audioData:
            data_request = await process_audio_request(
                audioData, task_string, sourceLanguageOptions, targetLanguageOptions
        )
    else:
        data_request = process_text_request(
            textInputArea, task_string, targetLanguageOptions, sourceLanguageOptions
        )

    url = f"{get_translation_service_url()}/modules/translation/process"
    translation_request = data_request

    try:
        logger.info("Forwarding to miner...")
        response = requests.post(url, json=translation_request, timeout=60)
        response.raise_for_status()

        if task_string.endswith("text"):
            logger.info(f"Returning text response {response.text[:50]}")
            return process_text_response(response, request, templates)
        else:
            logger.info(f"Returning audio response {response.text[:50]}")
            return process_audio_response(response, request, templates)
    except requests.RequestException as e:
        logger.error(f"Request failed: {str(e)}")
        raise HTTPException(
            status_code=500, detail=f"Translation service error: {str(e)}"
        ) from e

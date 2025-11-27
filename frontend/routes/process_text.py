from fastapi.templating import Jinja2Templates
from requests import Request, Response


def process_text_request(
    textInputArea: str,
    task_string: str,
    targetLanguageOptions: str,
    sourceLanguageOptions: str,
):    
    target_language = targetLanguageOptions.replace("\\", "").replace("\"", "")
    source_language = sourceLanguageOptions.replace("\\", "").replace("\"", "")
    return {
        "data": {
            "input": textInputArea,
            "task_string": task_string,
            "target_language": target_language,
            "source_language": source_language,
        }
    }
    

def process_text_response(
    text_response: Response,
    request: Request,
    templates: Jinja2Templates,
):
    data = text_response.text.replace("[CString(", "").replace(")]", "").replace("'", "").strip()
    return templates.TemplateResponse(
        "components/textOutput.html",
        {
            "request": request,
            "text": data,
        },
    )
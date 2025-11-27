import os


def get_translation_service_url() -> str:
    """Get the translation service base URL from environment."""
    url = os.environ.get("TRANSLATION_SERVICE_URL")
    if not url:
        raise ValueError(
            "TRANSLATION_SERVICE_URL environment variable is required. "
            "Set it to the base URL of your translation service."
        )
    return url.rstrip("/")


def get_host() -> str:
    """Get the server host from environment."""
    return os.environ.get("HOST", "0.0.0.0")


def get_port() -> int:
    """Get the server port from environment."""
    return int(os.environ.get("PORT", "8000"))

"""Gói cấu hình trung tâm của ứng dụng IdeaCritic AI."""

from config.settings import (
    APP_ICON,
    APP_TITLE,
    DEFAULT_TEMPERATURE,
    MAX_HISTORY_MESSAGES,
    MODEL_NAME,
    get_gemini_api_key,
    is_api_key_configured,
    validate_environment,
)

__all__ = [
    "APP_ICON",
    "APP_TITLE",
    "DEFAULT_TEMPERATURE",
    "MAX_HISTORY_MESSAGES",
    "MODEL_NAME",
    "get_gemini_api_key",
    "is_api_key_configured",
    "validate_environment",
]

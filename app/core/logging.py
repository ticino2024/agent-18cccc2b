import logging
from logging.config import dictConfig

from .config import get_settings


def configure_logging() -> None:
    """Configure structured logging for the application."""
    settings = get_settings()
    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                    "level": settings.log_level,
                }
            },
            "loggers": {
                "uvicorn": {"handlers": ["console"], "level": settings.log_level},
                "app": {"handlers": ["console"], "level": settings.log_level},
            },
        }
    )


logger = logging.getLogger("app")


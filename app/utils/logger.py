import logging
from logging.handlers import RotatingFileHandler
from app.config.settings import get_settings
import sys
import os
import json

settings = get_settings()

LOG_DIR = "logs"
LOG_FILE = f"{LOG_DIR}/app.log"

try:
    os.makedirs(LOG_DIR, exist_ok=True)
except Exception as e:
    print(f"[WARN] Could not create log directory: {e}", file=sys.stderr)

class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "time": self.formatTime(record, "%Y-%m-%d %H:%M:%S"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        if hasattr(record, "clerk_id"):
            log_record["clerk_id"] = record.clerk_id

        return json.dumps(log_record)

def setup_logging():
    root_logger = logging.getLogger()

    if root_logger.handlers:
        return

    log_level = logging.DEBUG if settings.environment == "development" else logging.INFO
    root_logger.setLevel(log_level)

    if settings.environment == "production":
        formatter = JsonFormatter()
    else:
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    try:
        file_handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=10 * 1024 * 1024,
            backupCount=5,
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    except Exception as e:
        root_logger.warning(f"File logging disabled: {e}")

def get_logger(name: str) -> logging.Logger:
    setup_logging()
    return logging.getLogger(name)
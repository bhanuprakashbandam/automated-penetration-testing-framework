import logging
import os
from config import Config


class Logger:
    """
    Standard logger for the penetration testing framework.
    Logs lifecycle events safely without sensitive data leakage.
    """

    _initialized = False

    def __init__(self):
        log_folder = getattr(Config, "LOG_FOLDER", "logs")
        log_file = getattr(Config, "LOG_FILE", "logs/pentest.log")

        # Create logs folder if it doesn't exist
        os.makedirs(log_folder, exist_ok=True)

        self.logger = logging.getLogger("PentestFramework")
        self.logger.setLevel(logging.INFO)

        # Avoid duplicate handlers
        if not self.logger.handlers:
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setLevel(logging.INFO)
            formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def info(self, message: str):
        """Log informational message."""
        self.logger.info(message)

    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)

    def error(self, message: str):
        """Log error message."""
        self.logger.error(message)
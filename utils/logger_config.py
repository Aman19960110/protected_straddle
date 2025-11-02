import logging
from logging.handlers import RotatingFileHandler
import os

# Create a logs directory if it doesn't exist
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

def get_logger(name: str) -> logging.Logger:
    """
    Creates and configures a logger for the given module name.
    Logs are written both to console and to a rotating log file.

    Usage:
        logger = get_logger(__name__)
        logger.info("Something happened")
    """

    # File handler (rotates after 5 MB, keeps 5 old files)
    log_file = os.path.join(LOG_DIR, f"{name.replace('.', '_')}.log")
    file_handler = RotatingFileHandler(
        log_file, maxBytes=5_000_000, backupCount=5, encoding="utf-8"
    )

    # Console handler
    console_handler = logging.StreamHandler()

    # Formatter (same for both)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Create or get the logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Avoid duplicate handlers if logger already exists
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger

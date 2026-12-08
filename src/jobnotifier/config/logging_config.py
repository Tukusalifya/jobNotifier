
import logging

from pathlib import Path
from datetime import datetime
from rich.logging import RichHandler
import os


# Dynamic logger that looks nice
def logging_config(name: str, log_file: str = None, level=logging.INFO):
    """
    Set up a logger with rich console output and environment-dependent file logging.

    :param name: Logger name (usually __name__)
    :param log_file: Optional specific log file name
    :param level: Logging level
    :return: Configured logger
    """

    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Avoid duplicate handlers
    if logger.handlers:
        return logger

    # Determine environment and log directory
    ENVIRONMENT = os.getenv("VERCEL")

    if ENVIRONMENT:
        log_dir = Path("/tmp/logs")
    else:
        log_dir = Path("logs")

    # Create logs directory
    log_dir.mkdir(parents=True, exist_ok=True)

    # Generate log filename if one wasn't provided
    if log_file is None:
        log_file = f"{name.split('.')[-1]}_{datetime.now().strftime('%Y%m%d')}.log"

    # File handler (no colors in file)
    file_handler = logging.FileHandler(
        log_dir / log_file,
        mode="a",
        encoding="utf-8"
    )
    file_handler.setLevel(level)

    # Rich console handler with colors
    console_handler = RichHandler(
        rich_tracebacks=True,
        markup=True,
        show_time=True,
        show_level=True,
        show_path=False
    )
    console_handler.setLevel(level)

    # Detailed formatter for file
    file_formatter = logging.Formatter(
        "%(asctime)s - %(name)s : %(funcName)s : %(lineno)d - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Simple formatter for rich console
    console_formatter = logging.Formatter(
        "%(message)s",
        datefmt="[%X]"
    )

    file_handler.setFormatter(file_formatter)
    console_handler.setFormatter(console_formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

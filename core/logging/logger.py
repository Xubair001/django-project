import os
import sys
from pathlib import Path

from loguru import logger

# Remove default handler
logger.remove()


def setup_logging(
    log_level: str = "INFO",
    log_dir: str = "logs",
    env: str = "development",
) -> None:
    """
    Configure loguru logger with both file and console handlers.

    Args:
        log_level: The logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_dir: Directory to store log files
        env: Environment type (development, staging, production)
    """
    # Create logs directory if it doesn't exist
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    # Format for logs
    log_format = (
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    )

    json_format = (
        '{"time": "{time:YYYY-MM-DD HH:mm:ss.SSS}", '
        '"level": "{level}", '
        '"logger": "{name}", '
        '"function": "{function}", '
        '"line": "{line}", '
        '"message": "{message}"}'
    )

    # Console handler - always enabled in development
    if env == "development":
        logger.add(
            sys.stdout,
            format=log_format,
            level=log_level,
            colorize=True,
        )

    # File handler - general logs
    logger.add(
        log_path / "app_{time:YYYY-MM-DD}.log",
        format=log_format,
        level=log_level,
        rotation="500 MB",
        retention="10 days",
        compression="zip",
    )

    # File handler - errors only
    logger.add(
        log_path / "errors_{time:YYYY-MM-DD}.log",
        format=log_format,
        level="ERROR",
        rotation="500 MB",
        retention="30 days",
        compression="zip",
    )

    # File handler - JSON format for structured logging (for ELK/logging services)
    logger.add(
        log_path / "structured_{time:YYYY-MM-DD}.jsonl",
        format=json_format,
        level=log_level,
        rotation="500 MB",
        retention="10 days",
        compression="zip",
        serialize=False,
    )

    logger.info(f"Logging initialized - Level: {log_level}, Environment: {env}")

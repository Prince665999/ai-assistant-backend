"""
Logging configuration with structured logging support.
"""

import json
import logging
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any, Dict, Optional

from loguru import logger

from app.core.config import settings


class JSONFormatter(logging.Formatter):
    """
    Custom JSON formatter for structured logging.
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            "thread": record.threadName,
            "process": record.process,
        }
        
        # Add extra fields if present
        if hasattr(record, "request_id"):
            log_data["request_id"] = record.request_id
        if hasattr(record, "user_id"):
            log_data["user_id"] = record.user_id
        if hasattr(record, "duration_ms"):
            log_data["duration_ms"] = record.duration_ms
        if hasattr(record, "path"):
            log_data["path"] = record.path
        if hasattr(record, "method"):
            log_data["method"] = record.method
        if hasattr(record, "status_code"):
            log_data["status_code"] = record.status_code
        if hasattr(record, "ip"):
            log_data["ip"] = record.ip
        if hasattr(record, "user_agent"):
            log_data["user_agent"] = record.user_agent
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra attributes
        if hasattr(record, "extra"):
            log_data.update(record.extra)
        
        return json.dumps(log_data)


class ColoredFormatter(logging.Formatter):
    """
    Colorful formatter for development.
    """
    
    COLORS = {
        "DEBUG": "\033[36m",    # Cyan
        "INFO": "\033[32m",     # Green
        "WARNING": "\033[33m",  # Yellow
        "ERROR": "\033[31m",    # Red
        "CRITICAL": "\033[35m", # Magenta
    }
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record with colors."""
        levelname = record.levelname
        color = self.COLORS.get(levelname, "\033[0m")
        reset = "\033[0m"
        
        timestamp = datetime.fromtimestamp(record.created).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        
        log_msg = (
            f"{color}{timestamp}{reset} | "
            f"{color}{levelname:<8}{reset} | "
            f"{color}{record.name}:{record.funcName}:{record.lineno}{reset} | "
            f"{record.getMessage()}"
        )
        
        # Add request_id if present
        if hasattr(record, "request_id"):
            log_msg += f" | request_id={record.request_id}"
        
        return log_msg


def setup_loguru():
    """
    Configure loguru for structured logging.
    """
    # Remove default logger
    logger.remove()
    
    # Create logs directory
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    if settings.APP_ENV == "production":
        # Production: JSON format for log aggregators
        logger.add(
            sys.stdout,
            format="{message}",
            level=settings.LOG_LEVEL,
            serialize=True,
            backtrace=True,
            diagnose=False,
        )
        
        # JSON file for ingestion
        logger.add(
            log_dir / "app.json",
            rotation="100 MB",
            retention="30 days",
            compression="gz",
            format="{message}",
            level="INFO",
            serialize=True,
        )
        
        # Error log file (just errors)
        logger.add(
            log_dir / "error.json",
            rotation="50 MB",
            retention="90 days",
            compression="gz",
            format="{message}",
            level="ERROR",
            serialize=True,
        )
    
    elif settings.APP_ENV == "staging":
        # Staging: Mix of readable and JSON
        logger.add(
            sys.stdout,
            format=(
                "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
                "<level>{level: <8}</level> | "
                "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
                "<level>{message}</level>"
            ),
            level=settings.LOG_LEVEL,
            colorize=True,
        )
        
        logger.add(
            log_dir / "staging.json",
            rotation="100 MB",
            retention="14 days",
            compression="gz",
            format="{message}",
            level="INFO",
            serialize=True,
        )
    
    else:
        # Development: Colorful, human-readable
        logger.add(
            sys.stdout,
            format=(
                "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
                "<level>{level: <8}</level> | "
                "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
                "<level>{message}</level>"
            ),
            level="DEBUG",
            colorize=True,
            backtrace=True,
            diagnose=True,
        )
        
        # Debug file for development
        logger.add(
            log_dir / "debug.log",
            rotation="10 MB",
            retention="7 days",
            format="{time} | {level} | {name}:{function}:{line} | {message}",
            level="DEBUG",
        )
    
    # Always keep a plain text log
    logger.add(
        log_dir / "app.log",
        rotation="100 MB",
        retention="30 days",
        compression="gz",
        format="{time} | {level} | {name}:{function}:{line} | {message}",
        level="INFO",
    )
    
    return logger


def configure_logging():
    """
    Configure logging for the application.
    """
    # Set up loguru
    loguru_logger = setup_loguru()
    
    # Configure standard logging
    logging.basicConfig(level=logging.INFO)
    
    # Reduce noise from third-party libraries
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    
    # Set up JSON formatter for standard logging (production only)
    if settings.APP_ENV == "production":
        for handler in logging.root.handlers:
            handler.setFormatter(JSONFormatter())
    
    return loguru_logger


class ContextLogger:
    """
    Logger with context (request_id, user_id, etc.).
    """
    
    def __init__(self):
        self._context = {}
    
    def bind(self, **kwargs):
        """Add context to logs."""
        self._context.update(kwargs)
        return self
    
    def info(self, message: str, **kwargs):
        """Log info with context."""
        logger.info(message, **{**self._context, **kwargs})
    
    def debug(self, message: str, **kwargs):
        """Log debug with context."""
        logger.debug(message, **{**self._context, **kwargs})
    
    def warning(self, message: str, **kwargs):
        """Log warning with context."""
        logger.warning(message, **{**self._context, **kwargs})
    
    def error(self, message: str, **kwargs):
        """Log error with context."""
        logger.error(message, **{**self._context, **kwargs})
    
    def critical(self, message: str, **kwargs):
        """Log critical with context."""
        logger.critical(message, **{**self._context, **kwargs})
    
    def exception(self, message: str, **kwargs):
        """Log exception with context."""
        logger.exception(message, **{**self._context, **kwargs})


# Initialize logger
log = configure_logging()
context_logger = ContextLogger()


# Convenience functions
def get_logger(name: str = "nexus-ai") -> ContextLogger:
    """Get a logger instance."""
    return context_logger


# Export functions for backward compatibility
def info(message: str, **kwargs):
    """Log info level."""
    context_logger.info(message, **kwargs)


def debug(message: str, **kwargs):
    """Log debug level."""
    context_logger.debug(message, **kwargs)


def warning(message: str, **kwargs):
    """Log warning level."""
    context_logger.warning(message, **kwargs)


def error(message: str, **kwargs):
    """Log error level."""
    context_logger.error(message, **kwargs)


def critical(message: str, **kwargs):
    """Log critical level."""
    context_logger.critical(message, **kwargs)


def exception(message: str, **kwargs):
    """Log exception level."""
    context_logger.exception(message, **kwargs)
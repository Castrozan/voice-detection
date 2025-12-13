"""Logging configuration for the application."""

import logging


def setup_logging(log_level: str = "INFO") -> None:
    """
    Configure application logging.

    Sets up basic logging configuration with a standard format including
    timestamp, logger name, log level, and message. Can be called multiple
    times - subsequent calls will only update the log level.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
                   Defaults to "INFO"
    """
    # Configure basic logging (only takes effect on first call)
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        force=False  # Don't reconfigure if already configured
    )
    
    # Update root logger level if different
    root_logger = logging.getLogger()
    requested_level = getattr(logging, log_level.upper())
    if root_logger.level != requested_level:
        root_logger.setLevel(requested_level)


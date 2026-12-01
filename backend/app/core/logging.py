"""Application logging configuration."""

import logging
import sys


def setup_logging(level: str = "INFO") -> None:
    """Configure application-wide logging.

    Logs to stdout with a consistent format suitable for container
    environments (Docker, Kubernetes, etc.).
    """
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        stream=sys.stdout,
    )


logger = logging.getLogger("booking")

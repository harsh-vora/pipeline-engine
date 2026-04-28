from __future__ import annotations

import logging


LOGGER = logging.getLogger("pipeline_engine.api")


def get_logger() -> logging.Logger:
    if not LOGGER.handlers:
        logging.basicConfig(level=logging.INFO)
    return LOGGER


def log_info(message: str, **fields: object) -> None:
    get_logger().info("%s %s", message, fields if fields else "")


def log_warning(message: str, **fields: object) -> None:
    get_logger().warning("%s %s", message, fields if fields else "")


def log_error(message: str, **fields: object) -> None:
    get_logger().error("%s %s", message, fields if fields else "")

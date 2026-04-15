import logging
import os
from logging.handlers import RotatingFileHandler

import config


def configure_logging():
    root_logger = logging.getLogger()
    if getattr(root_logger, "_smartpos_logging_configured", False):
        return

    level_name = str(getattr(config, "LOG_LEVEL", "INFO") or "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s level=%(levelname)s module=%(name)s message=%(message)s"
    )

    for handler in list(root_logger.handlers):
        root_logger.removeHandler(handler)

    root_logger.setLevel(level)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    log_dir = str(getattr(config, "LOG_DIR", "") or "")
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
        file_handler = RotatingFileHandler(
            os.path.join(log_dir, "smartpos.log"),
            maxBytes=int(getattr(config, "LOG_MAX_BYTES", 2_000_000)),
            backupCount=int(getattr(config, "LOG_BACKUP_COUNT", 5)),
            encoding="utf-8",
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)

    root_logger._smartpos_logging_configured = True

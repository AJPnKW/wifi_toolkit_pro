# ============================================================
# File: logging.py
# Version: 0.1.0
# Author: Andrew (AJPnKW)
# Created: 2025-09-13
# Description: Centralized logging setup for wifi_toolkit_pro
# ============================================================

import logging
from logging.handlers import TimedRotatingFileHandler

# [1] Logging Configuration

# [1.1] Setup Logging
# [1.1.1] setup_logging()
def setup_logging():
    """
    Configures NDJSON and readable logging with daily rotation.
    """
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    ndjson_handler = TimedRotatingFileHandler("logs/app/app.ndjson", when="midnight", backupCount=7)
    ndjson_handler.setFormatter(formatter)
    ndjson_handler.setLevel(logging.DEBUG)

    readable_handler = TimedRotatingFileHandler("logs/app/app_readable.log", when="midnight", backupCount=7)
    readable_handler.setFormatter(formatter)
    readable_handler.setLevel(logging.DEBUG)

    logging.basicConfig(level=logging.DEBUG, handlers=[ndjson_handler, readable_handler])

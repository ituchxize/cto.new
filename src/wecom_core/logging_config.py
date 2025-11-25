import logging
import sys


def setup_logging(level=logging.INFO, format_string=None):
    if format_string is None:
        format_string = "[%(asctime)s] %(name)s [%(levelname)s] %(message)s"
    
    logging.basicConfig(
        level=level,
        format=format_string,
        handlers=[logging.StreamHandler(sys.stdout)]
    )


def get_logger(name):
    return logging.getLogger(name)

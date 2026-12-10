import logging
import os

# Create logs directory if it doesn't exist
os.makedirs("logs", exist_ok=True)

"""
Configure logging
Sets the minimum logging level.
Defines how each log message appears.
Writes logs to a file and display logs in terminal
"""
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[logging.FileHandler("logs/pipeline.log"), logging.StreamHandler()],
)


def get_logger(name):
    """
    Return a logger for the calling module
    """

    return logging.getLogger(name)

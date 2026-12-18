"""Settings from environment variables: MODEL_PATH, API_KEYS, LOG_LEVEL."""
import os
from pathlib import Path
from dotenv import load_dotenv



def get_settings():
    load_dotenv()
    MODEL_PATH=os.environ.get("MODEL_PATH")
    API_KEYS=os.environ.get("MODEL_PATH")
    LOG_LEVEL=os.environ.get("MODEL_PATH")

    return MODEL_PATH, API_KEYS, LOG_LEVEL
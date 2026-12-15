import os
from dotenv import load_dotenv

# Load variables from the .env file
load_dotenv()


def get_int_env(name, default, minimum):
    """
    Read an environment variable, convert it to an integer,
    and validate its minimum allowed value.
    """

    raw_value = os.getenv(name, str(default))

    try:
        value = int(raw_value)
    except ValueError:
        raise ValueError(f"{name} must be a valid integer.")

    if value < minimum:
        raise ValueError(f"{name} must be at least {minimum}.")

    return value


# Read and validate configuration values with fallback default
API_URL = os.getenv("API_URL", "https://jsonplaceholder.typicode.com/users").strip()

if not API_URL:
    raise ValueError("API_URL cannot be empty.")

PAGE_SIZE = get_int_env(name="PAGE_SIZE", default=10, minimum=1)

MAX_RETRIES = get_int_env(name="MAX_RETRIES", default=3, minimum=1)

INITIAL_RETRY_DELAY = get_int_env(name="INITIAL_RETRY_DELAY", default=2, minimum=0)

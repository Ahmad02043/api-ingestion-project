
import requests
import time

API_URL = "https://jsonplaceholder.typicode.com/users"

MAX_RETRIES = 3
INITIAL_RETRY_DELAY = 2


def fetch_users():
    """
    Fetch user records from JSONPlaceholder API.
    Retry temporary failures using exponential backoff.
    Respect the Retry-After header for HTTP 429 responses.
    """

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"API request attempt {attempt}/{MAX_RETRIES}")

            response = requests.get(API_URL, timeout=30)
            response.raise_for_status()

            users = response.json()

            return users

        except requests.exceptions.JSONDecodeError as e:
            print(f"Invalid JSON response: {e}")
            return None

        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError,
        ) as e:
            error = e
            retry_after = None

        except requests.exceptions.HTTPError as e:

            status_code = e.response.status_code

            if status_code == 429 or status_code >= 500:
                error = e

                retry_after = (
                    e.response.headers.get("Retry-After")
                    if status_code == 429
                    else None
                )

            else:
                print(f"Permanent HTTP error: {e}")
                return None

        except requests.exceptions.RequestException as e:
            print(f"API request failed: {e}")
            return None

        if attempt < MAX_RETRIES:

            if retry_after and retry_after.isdigit():
                retry_delay = int(retry_after)
                print(f"Server requested retry after {retry_delay} seconds.")

            else:
                retry_delay = INITIAL_RETRY_DELAY * (2 ** (attempt - 1))

            print(f"Request failed: {error}")
            print(f"Retrying in {retry_delay} seconds...")

            time.sleep(retry_delay)

        else:
            print(f"API request failed after {MAX_RETRIES} attempts: {error}")

    return None

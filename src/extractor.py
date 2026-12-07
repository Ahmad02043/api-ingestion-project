import requests
import time

API_URL = "https://jsonplaceholder.typicode.com/users"

MAX_RETRIES = 3
INITIAL_RETRY_DELAY = 2
PAGE_SIZE = 3


def fetch_page(page, limit):
    """
    Fetch one page of users.
    Retry temporary failures using exponential backoff.
    Respect the Retry-After header for HTTP 429 responses.
    """

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"API request attempt {attempt}/{MAX_RETRIES} - Page {page}")

            response = requests.get(
                API_URL, params={"_page": page, "_limit": limit}, timeout=30
            )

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


def fetch_users():
    """
    Fetch all users using page-based pagination.
    """

    all_users = []
    page = 1

    while True:

        users = fetch_page(page, PAGE_SIZE)

        if users is None:
            print("Failed to retrieve a page. Stopping extraction.")
            return None

        if len(users) == 0:
            print("No more users found. Pagination completed.")
            break

        all_users.extend(users)

        print(f"Page {page}: Retrieved {len(users)} users.")

        page += 1

    print(f"Total users retrieved: {len(all_users)}")

    return all_users

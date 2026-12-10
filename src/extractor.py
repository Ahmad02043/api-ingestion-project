import requests
import time
from src.logger import get_logger

logger = get_logger(__name__)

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
            logger.info(
                "API request attempt %s/%s - Page %s", attempt, MAX_RETRIES, page
            )

            response = requests.get(
                API_URL, params={"_page": page, "_limit": limit}, timeout=30
            )

            response.raise_for_status()

            users = response.json()

            logger.debug("Page %s response received successfully.", page)

            return users

        except requests.exceptions.JSONDecodeError:
            logger.exception("Invalid JSON response received for page %s.", page)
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
                logger.error("Permanent HTTP error on page %s: %s", page, e)
                return None

        except requests.exceptions.RequestException:
            logger.exception("API request failed for page %s.", page)
            return None

        if attempt < MAX_RETRIES:

            if retry_after and retry_after.isdigit():
                retry_delay = int(retry_after)
                logger.warning("Server requested retry after %s seconds.", retry_delay)

            else:
                retry_delay = INITIAL_RETRY_DELAY * (2 ** (attempt - 1))

            logger.warning("Request failed: %s", error)
            logger.warning("Retrying in %s seconds...", retry_delay)

            time.sleep(retry_delay)

        else:
            logger.error(
                "API request failed after %s attempts for page %s: %s",
                MAX_RETRIES,
                page,
                error,
            )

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
            logger.error("Failed to retrieve page %s. Stopping extraction.", page)
            return None

        if len(users) == 0:
            logger.info("No more users found. Pagination completed.")
            break

        all_users.extend(users)

        logger.info("Page %s: Retrieved %s users.", page, len(users))

        page += 1

    logger.info("Total users retrieved: %s", len(all_users))

    return all_users

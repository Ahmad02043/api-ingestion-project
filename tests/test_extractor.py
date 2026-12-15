import pytest
import requests
from unittest.mock import patch, Mock, call
from src.extractor import fetch_page, fetch_users


# 1. SUCCESSFUL API REQUEST
def test_fetch_page_success():
    """
    Verify that fetch_page() successfully retrieves users
    when the API returns a valid response.
    """

    # Create a mock API response containing two users.
    mock_response = Mock()

    mock_response.json.return_value = [
        {"id": 1, "name": "User One"},
        {"id": 2, "name": "User Two"},
    ]

    # Replace the real API request with our mock response.
    with patch("src.extractor.requests.get", return_value=mock_response) as mock_get:

        result = fetch_page(page=1, limit=3)

    # Verify that the expected users were returned.
    assert len(result) == 2
    assert result[0]["id"] == 1
    assert result[1]["id"] == 2

    # Verify that only one API request was made.
    mock_get.assert_called_once()


# 2. PAGINATION
def test_fetch_users_pagination():
    """
    Verify that fetch_users() retrieves multiple pages,
    combines their records, and stops at an empty page.
    """

    # Simulate users returned from the first two pages.
    page_1 = [{"id": 1, "name": "User One"}, {"id": 2, "name": "User Two"}]

    page_2 = [{"id": 3, "name": "User Three"}]

    # Simulate two populated pages followed by an empty page.
    with patch(
        "src.extractor.fetch_page", side_effect=[page_1, page_2, []]
    ) as mock_fetch:

        result = fetch_users()

    # Verify that records from all pages were combined.
    assert len(result) == 3
    assert result[0]["id"] == 1
    assert result[1]["id"] == 2
    assert result[2]["id"] == 3

    # Verify that three pages were requested.
    mock_fetch.assert_has_calls([call(1, 10), call(2, 10), call(3, 10)])

    assert mock_fetch.call_count == 3


# 3. RETRY AFTER TIMEOUT
def test_fetch_page_retries_after_timeout():
    """
    Verify that fetch_page() retries when an API request
    fails due to a timeout and succeeds on the next attempt.
    """

    # Create a successful response for the second attempt.
    mock_response = Mock()

    mock_response.json.return_value = [{"id": 1, "name": "User One"}]

    # First request times out; second request succeeds.
    with patch(
        "src.extractor.requests.get",
        side_effect=[requests.exceptions.Timeout, mock_response],
    ) as mock_get, patch("src.extractor.time.sleep") as mock_sleep:

        result = fetch_page(page=1, limit=3)

    # Verify that the successful response was returned.
    assert len(result) == 1
    assert result[0]["id"] == 1

    # Verify that the request was retried.
    assert mock_get.call_count == 2

    # Verify the first exponential backoff delay.
    mock_sleep.assert_called_once_with(2)


# 4. MAXIMUM RETRIES EXCEEDED
def test_fetch_page_max_retries_exceeded():
    """
    Verify that fetch_page() stops after MAX_RETRIES
    when every API request times out.
    """

    # Simulate a timeout on all three attempts.
    with patch(
        "src.extractor.requests.get", side_effect=requests.exceptions.Timeout
    ) as mock_get, patch("src.extractor.time.sleep") as mock_sleep:

        result = fetch_page(page=1, limit=3)

    # Verify that extraction failed.
    assert result is None

    # Verify that exactly three attempts were made.
    assert mock_get.call_count == 3

    # Verify exponential backoff delays: 2 and 4 seconds.
    assert mock_sleep.call_count == 2

    mock_sleep.assert_has_calls([call(2), call(4)])


# 5. PERMANENT HTTP ERROR (404)
def test_fetch_page_permanent_http_error():
    """
    Verify that permanent HTTP errors such as 404
    are not retried.
    """

    # Create a mock 404 response.
    mock_response = Mock()
    mock_response.status_code = 404

    # Configure raise_for_status() to raise an HTTPError.
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "404 Client Error", response=mock_response
    )

    with patch(
        "src.extractor.requests.get", return_value=mock_response
    ) as mock_get, patch("src.extractor.time.sleep") as mock_sleep:

        result = fetch_page(page=1, limit=3)

    # Verify that the function returned None.
    assert result is None

    # Permanent errors should not trigger retries.
    mock_get.assert_called_once()

    # No retry delay should occur.
    mock_sleep.assert_not_called()


# 6. HTTP 500 SERVER ERROR
def test_fetch_page_retries_after_server_error():
    """
    Verify that HTTP 500 server errors trigger retries
    and that a later successful request returns the data.
    """

    # Create a successful response for the second attempt.
    mock_success = Mock()

    mock_success.json.return_value = [{"id": 1, "name": "User One"}]

    # Create a mock HTTP 500 response.
    mock_error = Mock()
    mock_error.status_code = 500

    mock_error.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "500 Server Error", response=mock_error
    )

    with patch(
        "src.extractor.requests.get", side_effect=[mock_error, mock_success]
    ) as mock_get, patch("src.extractor.time.sleep") as mock_sleep:

        result = fetch_page(page=1, limit=3)

    # Verify that the second attempt returned valid data.
    assert len(result) == 1
    assert result[0]["id"] == 1

    # Verify that the request was retried.
    assert mock_get.call_count == 2

    # Verify the retry delay.
    mock_sleep.assert_called_once_with(2)


# 7. HTTP 429 RATE LIMITING
def test_fetch_page_respects_retry_after_header():
    """
    Verify that HTTP 429 responses respect the Retry-After
    header instead of using the default backoff delay.
    """

    # Create a successful response for the second attempt.
    mock_success = Mock()

    mock_success.json.return_value = [{"id": 1, "name": "User One"}]

    # Create a mock HTTP 429 response.
    mock_error = Mock()
    mock_error.status_code = 429

    mock_error.headers = {"Retry-After": "5"}

    mock_error.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "429 Too Many Requests", response=mock_error
    )

    with patch(
        "src.extractor.requests.get", side_effect=[mock_error, mock_success]
    ) as mock_get, patch("src.extractor.time.sleep") as mock_sleep:

        result = fetch_page(page=1, limit=3)

    # Verify that the second request succeeded.
    assert len(result) == 1
    assert result[0]["id"] == 1

    # Verify that the request was retried.
    assert mock_get.call_count == 2

    # Verify that the server-requested delay was respected.
    mock_sleep.assert_called_once_with(5)


# 8. INVALID JSON RESPONSE
def test_fetch_page_invalid_json():
    """
    Verify that fetch_page() handles invalid JSON responses
    without attempting unnecessary retries.
    """

    mock_response = Mock()

    # Simulate a response containing invalid JSON.
    mock_response.json.side_effect = requests.exceptions.JSONDecodeError(
        "Invalid JSON", "invalid response", 0
    )

    with patch(
        "src.extractor.requests.get", return_value=mock_response
    ) as mock_get, patch("src.extractor.time.sleep") as mock_sleep:

        result = fetch_page(page=1, limit=3)

    # Invalid JSON should return None.
    assert result is None

    # Invalid JSON is not retried in the current implementation.
    mock_get.assert_called_once()
    mock_sleep.assert_not_called()


# 9. PAGINATION FAILURE
def test_fetch_users_returns_none_when_page_fails():
    """
    Verify that fetch_users() stops extraction and returns None
    when one of the pages cannot be retrieved.
    """

    page_1 = [{"id": 1, "name": "User One"}]

    # First page succeeds; second page fails.
    with patch("src.extractor.fetch_page", side_effect=[page_1, None]) as mock_fetch:

        result = fetch_users()

    # The pipeline should not return incomplete records.
    assert result is None

    # Verify that extraction stopped after the failed page.
    assert mock_fetch.call_count == 2

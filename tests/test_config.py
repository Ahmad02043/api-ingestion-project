import importlib
import pytest
import dotenv
import config


def test_valid_configuration(monkeypatch):
    """
    Test that valid environment variables are loaded correctly.
    """

    monkeypatch.setenv("API_URL", "https://example.com/users")
    monkeypatch.setenv("PAGE_SIZE", "20")
    monkeypatch.setenv("MAX_RETRIES", "5")
    monkeypatch.setenv("INITIAL_RETRY_DELAY", "3")

    importlib.reload(config)

    assert config.API_URL == "https://example.com/users"
    assert config.PAGE_SIZE == 20
    assert config.MAX_RETRIES == 5
    assert config.INITIAL_RETRY_DELAY == 3


def test_default_configuration(monkeypatch):
    """
    Test that default values are used when environment variables are missing.
    """

    monkeypatch.delenv("API_URL", raising=False)
    monkeypatch.delenv("PAGE_SIZE", raising=False)
    monkeypatch.delenv("MAX_RETRIES", raising=False)
    monkeypatch.delenv("INITIAL_RETRY_DELAY", raising=False)

    # Prevent config.py from loading values from the actual .env file.
    monkeypatch.setattr(config, "load_dotenv", lambda: False)

    importlib.reload(config)

    assert config.API_URL == "https://jsonplaceholder.typicode.com/users"
    assert config.PAGE_SIZE == 10
    assert config.MAX_RETRIES == 3
    assert config.INITIAL_RETRY_DELAY == 2


@pytest.mark.parametrize(
    "variable, value",
    [
        ("PAGE_SIZE", "abc"),
        ("MAX_RETRIES", "hello"),
        ("INITIAL_RETRY_DELAY", "xyz"),
    ],
)
def test_invalid_integer_configuration(monkeypatch, variable, value):
    """
    Test that non-numeric configuration values raise ValueError.
    """

    monkeypatch.setenv(variable, value)

    with pytest.raises(ValueError, match=f"{variable} must be a valid integer"):
        importlib.reload(config)


@pytest.mark.parametrize(
    "variable, value, expected_error",
    [
        ("PAGE_SIZE", "-5", "PAGE_SIZE must be at least 1"),
        ("PAGE_SIZE", "0", "PAGE_SIZE must be at least 1"),
        ("MAX_RETRIES", "0", "MAX_RETRIES must be at least 1"),
        ("INITIAL_RETRY_DELAY", "-2", "INITIAL_RETRY_DELAY must be at least 0"),
    ],
)
def test_configuration_below_minimum(monkeypatch, variable, value, expected_error):
    """
    Test that configuration values below their minimum are rejected.
    """

    monkeypatch.setenv(variable, value)

    with pytest.raises(ValueError, match=expected_error):
        importlib.reload(config)


def test_empty_api_url(monkeypatch):
    """
    Test that an empty API URL raises ValueError.
    """

    monkeypatch.setenv("API_URL", "")

    with pytest.raises(ValueError, match="API_URL cannot be empty"):
        importlib.reload(config)

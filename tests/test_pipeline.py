import pandas as pd
import pytest
from unittest.mock import patch
from src.pipeline import run_pipeline

# Sample API response used by our mocked extraction function.
sample_users = [
    {"id": 1, "name": "Ahmad", "email": "ahmad@example.com"},
    {"id": 2, "name": "Ali", "email": "ali@example.com"},
]


# Sample DataFrame returned by the transformation process.
sample_dataframe = pd.DataFrame([{"id": 1, "name": "Ahmad"}, {"id": 2, "name": "Ali"}])


@patch("src.pipeline.save_to_sqlite")
@patch("src.pipeline.save_processed_data")
@patch("src.pipeline.validate_dataframe")
@patch("src.pipeline.remove_duplicates")
@patch("src.pipeline.clean_missing_values")
@patch("src.pipeline.create_dataframe")
@patch("src.pipeline.transform_users")
@patch("src.pipeline.validate_users")
@patch("src.pipeline.save_raw_data")
@patch("src.pipeline.fetch_users")
def test_pipeline_success(
    mock_fetch,
    mock_save_raw,
    mock_validate,
    mock_transform,
    mock_create_df,
    mock_clean,
    mock_remove_duplicates,
    mock_validate_df,
    mock_save_csv,
    mock_save_sqlite,
):
    # Arrange: Configure every pipeline stage to return successful data.
    mock_fetch.return_value = sample_users
    mock_validate.return_value = (["valid_user_1", "valid_user_2"], [])
    mock_transform.return_value = [{"id": 1}, {"id": 2}]
    mock_create_df.return_value = sample_dataframe
    mock_clean.return_value = sample_dataframe
    mock_remove_duplicates.return_value = sample_dataframe

    # Act: Execute the pipeline.
    result = run_pipeline()

    # Assert: The pipeline returns the final DataFrame.
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2

    # Verify that each important stage was called.
    mock_fetch.assert_called_once()
    mock_save_raw.assert_called_once_with(sample_users)
    mock_validate.assert_called_once_with(sample_users)
    mock_transform.assert_called_once()
    mock_create_df.assert_called_once()
    mock_clean.assert_called_once()
    mock_remove_duplicates.assert_called_once()
    mock_validate_df.assert_called_once()
    mock_save_csv.assert_called_once()
    mock_save_sqlite.assert_called_once()


@patch("src.pipeline.fetch_users")
def test_pipeline_stops_when_no_users_received(mock_fetch):
    # Arrange: Simulate an empty API response.
    mock_fetch.return_value = []

    # Act: Execute the pipeline.
    result = run_pipeline()

    # Assert: Pipeline stops and returns None.
    assert result is None

    # No later pipeline stages should execute.
    mock_fetch.assert_called_once()


@patch("src.pipeline.validate_users")
@patch("src.pipeline.save_raw_data")
@patch("src.pipeline.fetch_users")
def test_pipeline_stops_when_no_valid_users(mock_fetch, mock_save_raw, mock_validate):
    # Arrange: Extraction succeeds, but every record fails validation.
    mock_fetch.return_value = sample_users
    mock_validate.return_value = ([], sample_users)

    # Act: Execute the pipeline.
    result = run_pipeline()

    # Assert: Pipeline stops and returns None.
    assert result is None

    # Raw data is saved before validation.
    mock_save_raw.assert_called_once_with(sample_users)

    # Validation is performed.
    mock_validate.assert_called_once_with(sample_users)


@patch("src.pipeline.save_raw_data")
@patch("src.pipeline.fetch_users")
def test_pipeline_handles_extraction_exception(mock_fetch, mock_save_raw):
    # Arrange: Simulate an unexpected extraction error.
    mock_fetch.side_effect = Exception("API extraction failed")

    # Act: Execute the pipeline.
    result = run_pipeline()

    # Assert: Pipeline catches the exception and returns None.
    assert result is None

    # Raw data storage should not run after extraction fails.
    mock_save_raw.assert_not_called()


@patch("src.pipeline.save_raw_data")
@patch("src.pipeline.fetch_users")
def test_pipeline_handles_storage_exception(mock_fetch, mock_save_raw):
    # Arrange: Extraction succeeds, but raw data storage fails.
    mock_fetch.return_value = sample_users
    mock_save_raw.side_effect = Exception("Storage failed")

    # Act: Execute the pipeline.
    result = run_pipeline()

    # Assert: Pipeline catches the exception and returns None.
    assert result is None

    # Confirm that raw storage was attempted.
    mock_save_raw.assert_called_once_with(sample_users)

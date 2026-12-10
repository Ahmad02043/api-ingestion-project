from src.extractor import fetch_users
from src.storage import save_raw_data, save_processed_data, save_to_sqlite
from src.validator import validate_users
from src.transformer import (
    transform_users,
    create_dataframe,
    clean_missing_values,
    remove_duplicates,
    validate_dataframe,
)
from src.logger import get_logger

logger = get_logger(__name__)


def run_pipeline():
    """
    Execute the complete API ingestion pipeline.
    Handle unexpected errors and stop execution safely.
    """

    try:
        # Step 1: Extract data
        logger.info("Starting data extraction...")

        users = fetch_users()

        if not users:
            logger.warning("No users received. Pipeline stopped.")
            return None

        logger.info("Successfully extracted %s users.", len(users))

        # Step 2: Save original API response
        logger.info("Saving raw data...")

        save_raw_data(users)

        # Step 3: Validate data
        logger.info("Validating data...")

        valid_users, invalid_users = validate_users(users)

        logger.info("Total users: %s", len(users))
        logger.info("Valid users: %s", len(valid_users))
        logger.info("Invalid users: %s", len(invalid_users))

        if not valid_users:
            logger.warning("No valid users available. Pipeline stopped.")
            return None

        # Step 4: Transform valid records
        logger.info("Transforming data...")

        transformed_users = transform_users(valid_users)

        # Step 5: Create DataFrame
        logger.info("Creating DataFrame...")

        df = create_dataframe(transformed_users)

        # Step 6: Clean missing values
        logger.info("Cleaning missing values...")

        df = clean_missing_values(df)

        # Step 7: Remove duplicates
        logger.info("Removing duplicate records...")

        df = remove_duplicates(df)

        # Step 8: Validate final DataFrame
        logger.info("Validating final DataFrame...")

        validate_dataframe(df)

        # Step 9: Save processed data as CSV
        logger.info("Saving processed data...")

        save_processed_data(df)

        # Step 10: Save processed data into SQLite
        logger.info("Saving data to SQLite...")

        save_to_sqlite(df)

        logger.info("Pipeline completed successfully!")

        return df

    except Exception:
        logger.exception("Pipeline failed due to an unexpected error.")
        return None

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


def run_pipeline():
    """
    Execute the complete API ingestion pipeline.
    Handle unexpected errors and stop execution safely.
    """

    try:
        # Step 1: Extract data
        print("\nStarting data extraction...")

        users = fetch_users()

        if not users:
            print("No users received. Pipeline stopped.")
            return None

        print(f"Successfully extracted {len(users)} users.")

        # Step 2: Save original API response
        print("\nSaving raw data...")

        save_raw_data(users)

        # Step 3: Validate data
        print("\nValidating data...")

        valid_users, invalid_users = validate_users(users)

        print("Total users:", len(users))
        print("Valid users:", len(valid_users))
        print("Invalid users:", len(invalid_users))

        if not valid_users:
            print("No valid users available. Pipeline stopped.")
            return None

        # Step 4: Transform valid records
        print("\nTransforming data...")

        transformed_users = transform_users(valid_users)

        # Step 5: Create DataFrame
        print("\nCreating DataFrame...")

        df = create_dataframe(transformed_users)

        # Step 6: Clean missing values
        print("\nCleaning missing values...")

        df = clean_missing_values(df)

        # Step 7: Remove duplicates
        print("\nRemoving duplicate records...")

        df = remove_duplicates(df)

        # Step 8: Validate final DataFrame
        print("\nValidating final DataFrame...")

        validate_dataframe(df)

        # Step 9: Save processed data as CSV
        print("\nSaving processed data...")

        save_processed_data(df)

        # Step 10: Save processed data into SQLite
        print("\nSaving data to SQLite...")

        save_to_sqlite(df)

        print("\nPipeline completed successfully!")

        return df

    except Exception as e:
        print(f"\nPipeline failed: {e}")
        return None

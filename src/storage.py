import json
import sqlite3
from pathlib import Path


def save_raw_data(data, filename="users.json"):
    """
    Save original API data as a JSON file.
    """

    output_directory = Path("data/raw")

    output_directory.mkdir(parents=True, exist_ok=True)

    output_file = output_directory / filename

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(f"Raw data saved successfully: {output_file}")


def save_processed_data(dataframe, filename="users.csv"):
    """
    Save processed data as a CSV file.
    """
    output_directory = Path("data/processed")

    output_directory.mkdir(parents=True, exist_ok=True)

    output_file = output_directory / filename

    dataframe.to_csv(output_file, index=False, encoding="utf-8")

    print(f"Processed data saved successfully: {output_file}")


def save_to_sqlite(dataframe, database_name="users.db", table_name="users"):
    """
    Save processed dataframe to SQLite databse
    """

    # Step 1: create a databse directory
    output_directory = Path("data/processed")
    output_directory.mkdir(parents=True, exist_ok=True)

    # Step 2: define database path
    database_path = output_directory / database_name

    # Step 3: connect to SQLite databse
    connection = sqlite3.connect(database_path)

    try:
        # Step 4: save dataframe into SQLite table
        dataframe.to_sql(
            name=table_name, con=connection, if_exists="replace", index=False
        )

        print(f"Data successfully saved to SQLite: {database_path}")

    finally:
        # Step 5: close databse connection
        connection.close()

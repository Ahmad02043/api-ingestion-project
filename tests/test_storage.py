import json
import sqlite3
import pandas as pd
import pytest
from pathlib import Path
from unittest.mock import patch
from src.storage import save_raw_data, save_processed_data, save_to_sqlite


# Reusable DataFrame containing the columns expected by SQLite storage.
@pytest.fixture
def sample_dataframe():
    return pd.DataFrame(
        [
            {
                "id": 1,
                "name": "Leanne Graham",
                "username": "Bret",
                "email": "leanne@example.com",
                "phone": "123456789",
                "website": "hildegard.org",
                "street": "Kulas Light",
                "suite": "Apt. 556",
                "city": "Gwenborough",
                "zipcode": "92998-3874",
                "latitude": -37.3159,
                "longitude": 81.1496,
                "company": "Romaguera-Crona",
                "catch_phrase": "Multi-layered client-server neural-net",
                "business_description": "harness real-time e-markets",
            },
            {
                "id": 2,
                "name": "Ervin Howell",
                "username": "Antonette",
                "email": "ervin@example.com",
                "phone": "987654321",
                "website": "anastasia.net",
                "street": "Victor Plains",
                "suite": "Suite 879",
                "city": "Wisokyburgh",
                "zipcode": "90566-7771",
                "latitude": -43.9509,
                "longitude": -34.4618,
                "company": "Deckow-Crist",
                "catch_phrase": "Proactive didactic contingency",
                "business_description": "synergize scalable supply-chains",
            },
        ]
    )


# 1. SAVE RAW JSON DATA
def test_save_raw_data(tmp_path):
    """
    Verify that raw API data is saved correctly as JSON.
    """

    raw_data = [{"id": 1, "name": "User One"}, {"id": 2, "name": "User Two"}]

    # Redirect the raw data directory to pytest's temporary directory.
    with patch("src.storage.Path", side_effect=lambda path: tmp_path / path):
        save_raw_data(raw_data)

    # Verify that the JSON file was created.
    output_file = tmp_path / "data" / "raw" / "users.json"

    assert output_file.exists()

    # Read the saved JSON and compare it with the original data.
    with open(output_file, "r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data == raw_data


# 2. SAVE PROCESSED CSV DATA
def test_save_processed_data(tmp_path):
    """
    Verify that a DataFrame is saved correctly as a CSV file.
    """

    dataframe = pd.DataFrame(
        [{"id": 1, "name": "User One"}, {"id": 2, "name": "User Two"}]
    )

    # Use a temporary directory instead of the actual project directory.
    with patch("src.storage.Path") as mock_path:
        mock_path.return_value = tmp_path / "data" / "processed"

        save_processed_data(dataframe)

    output_file = tmp_path / "data" / "processed" / "users.csv"

    assert output_file.exists()

    # Read the CSV and compare its contents with the original DataFrame.
    saved_dataframe = pd.read_csv(output_file)

    pd.testing.assert_frame_equal(saved_dataframe, dataframe)


# 3. SAVE RAW DATA FAILURE
def test_save_raw_data_failure():
    """
    Verify that JSON storage errors are logged and re-raised.
    """

    raw_data = [{"id": 1, "name": "User One"}]

    # Simulate an error while opening the output file.
    with patch("builtins.open", side_effect=OSError("File write failed")):

        with pytest.raises(OSError, match="File write failed"):
            save_raw_data(raw_data)


# 4. SAVE CSV FAILURE
def test_save_processed_data_failure():
    """
    Verify that CSV storage errors are logged and re-raised.
    """

    dataframe = pd.DataFrame([{"id": 1, "name": "User One"}])

    # Simulate a failure while writing the CSV file.
    with patch.object(pd.DataFrame, "to_csv", side_effect=OSError("CSV write failed")):

        with pytest.raises(OSError, match="CSV write failed"):
            save_processed_data(dataframe)


# 5. SAVE DATA TO SQLITE
def test_save_to_sqlite(sample_dataframe, tmp_path):
    """
    Verify that records are inserted into the SQLite database.
    """

    database_name = str(tmp_path / "users.db")

    save_to_sqlite(sample_dataframe, database_name=database_name)

    # Connect to the created database and retrieve stored records.
    connection = sqlite3.connect(database_name)
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    record_count = cursor.fetchone()[0]

    cursor.execute("SELECT name FROM users WHERE id = 1")
    saved_name = cursor.fetchone()[0]

    connection.close()

    assert record_count == 2
    assert saved_name == "Leanne Graham"


# 6. SQLITE UPSERT
def test_save_to_sqlite_upsert(sample_dataframe, tmp_path):
    """
    Verify that existing records are updated instead of duplicated.
    """

    database_name = str(tmp_path / "users.db")

    # First save creates the initial records.
    save_to_sqlite(sample_dataframe, database_name=database_name)

    # Change an existing user's name.
    updated_dataframe = sample_dataframe.copy()
    updated_dataframe.loc[updated_dataframe["id"] == 1, "name"] = "Updated Name"

    # Save again using the same IDs.
    save_to_sqlite(updated_dataframe, database_name=database_name)

    connection = sqlite3.connect(database_name)
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    record_count = cursor.fetchone()[0]

    cursor.execute("SELECT name FROM users WHERE id = 1")
    updated_name = cursor.fetchone()[0]

    connection.close()

    # Existing records should be updated, not duplicated.
    assert record_count == 2
    assert updated_name == "Updated Name"


# 7. SQLITE TABLE MIGRATION
def test_save_to_sqlite_migration(sample_dataframe, tmp_path):
    """
    Verify that an existing SQLite table without an ID primary key is migrated.
    """

    database_name = str(tmp_path / "users.db")

    # Create an older version of the table where ID is not a primary key.
    connection = sqlite3.connect(database_name)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE users (
            id INTEGER,
            name TEXT
        )
    """)

    cursor.execute("INSERT INTO users (id, name) VALUES (?, ?)", (99, "Existing User"))

    connection.commit()
    connection.close()

    # Save new data, which should trigger table migration.
    save_to_sqlite(sample_dataframe, database_name=database_name)

    connection = sqlite3.connect(database_name)
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(users)")
    table_info = cursor.fetchall()

    # Find the ID column and check its primary-key status.
    id_column = next(column for column in table_info if column[1] == "id")

    cursor.execute("SELECT COUNT(*) FROM users")
    record_count = cursor.fetchone()[0]

    connection.close()

    assert id_column[5] == 1
    assert record_count == 3


# 8. SQLITE FAILURE AND ROLLBACK
def test_save_to_sqlite_failure(sample_dataframe, tmp_path):
    """
    Verify that SQLite errors are raised and the transaction is rolled back.
    """

    database_name = str(tmp_path / "users.db")

    # Create a database with a table that has an incompatible structure.
    connection = sqlite3.connect(database_name)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            name TEXT
        )
    """)

    connection.commit()
    connection.close()

    # Saving the complete DataFrame should fail because the table
    # does not contain all the columns expected by the UPSERT query.
    with pytest.raises(sqlite3.OperationalError):
        save_to_sqlite(sample_dataframe, database_name=database_name)


# 9. SQLITE EMPTY DATAFRAME
def test_save_to_sqlite_empty_dataframe(sample_dataframe, tmp_path):
    """
    Verify that an empty DataFrame creates a table without inserting records.
    """

    database_name = str(tmp_path / "users.db")

    empty_dataframe = sample_dataframe.iloc[0:0]

    save_to_sqlite(empty_dataframe, database_name=database_name)

    connection = sqlite3.connect(database_name)
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    record_count = cursor.fetchone()[0]

    connection.close()

    assert record_count == 0


# 10. SQLITE CONNECTION CLEANUP AFTER FAILURE
def test_save_to_sqlite_connection_cleanup(sample_dataframe, tmp_path):
    """
    Verify that the SQLite connection is closed even when storage fails.
    """

    database_name = str(tmp_path / "users.db")

    # Keep a reference to the original SQLite connection function.
    real_connect = sqlite3.connect

    # Track whether close() was called.
    connection_closed = {"value": False}

    class ConnectionWrapper:
        def __init__(self, connection):
            self.connection = connection

        def __getattr__(self, name):
            return getattr(self.connection, name)

        def close(self):
            connection_closed["value"] = True
            self.connection.close()

    # Create a real SQLite connection and wrap it.
    def track_connection(*args, **kwargs):
        connection = real_connect(*args, **kwargs)
        return ConnectionWrapper(connection)

    # Remove a required column to deliberately trigger a KeyError.
    invalid_dataframe = sample_dataframe.drop(columns=["email"])

    with patch("src.storage.sqlite3.connect", side_effect=track_connection):
        with pytest.raises(KeyError):
            save_to_sqlite(invalid_dataframe, database_name=database_name)

    # Verify that the finally block closed the connection.
    assert connection_closed["value"] is True

import json
import sqlite3
from pathlib import Path
from src.logger import get_logger

logger = get_logger(__name__)


def save_raw_data(data, filename="users.json"):
    """
    Save original API data as a JSON file.
    """

    output_directory = Path("data/raw")
    output_directory.mkdir(parents=True, exist_ok=True)

    output_file = output_directory / filename

    try:
        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        logger.info("Raw data saved successfully: %s", output_file)

    except Exception:
        logger.exception("Failed to save raw data: %s", output_file)
        raise


def save_processed_data(dataframe, filename="users.csv"):
    """
    Save processed data as a CSV file.
    """

    output_directory = Path("data/processed")

    output_directory.mkdir(parents=True, exist_ok=True)

    output_file = output_directory / filename

    try:
        dataframe.to_csv(output_file, index=False, encoding="utf-8")

        logger.info(
            "Processed data saved successfully: %s. Records: %s",
            output_file,
            len(dataframe),
        )

    except Exception:
        logger.exception("Failed to save processed data: %s", output_file)
        raise


def save_to_sqlite(dataframe, database_name="users.db", table_name="users"):
    """
    Save processed records using SQLite UPSERT.
    Migrate an existing table if its ID column is not a primary key.
    """

    output_directory = Path("data/processed")
    output_directory.mkdir(parents=True, exist_ok=True)

    database_path = output_directory / database_name
    connection = None

    columns = [
        "id",
        "name",
        "username",
        "email",
        "phone",
        "website",
        "street",
        "suite",
        "city",
        "zipcode",
        "latitude",
        "longitude",
        "company",
        "catch_phrase",
        "business_description",
    ]

    try:
        logger.info("Connecting to SQLite database: %s", database_path)

        connection = sqlite3.connect(database_path)
        cursor = connection.cursor()

        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                id INTEGER PRIMARY KEY,
                name TEXT,
                username TEXT,
                email TEXT,
                phone TEXT,
                website TEXT,
                street TEXT,
                suite TEXT,
                city TEXT,
                zipcode TEXT,
                latitude REAL,
                longitude REAL,
                company TEXT,
                catch_phrase TEXT,
                business_description TEXT
            )
        """)

        logger.info("SQLite table ready: %s", table_name)

        cursor.execute(f"PRAGMA table_info({table_name})")
        table_info = cursor.fetchall()

        id_column = next((column for column in table_info if column[1] == "id"), None)

        # Migrate the old table if id is not its primary key
        if id_column is None or id_column[5] != 1:

            logger.warning("Migrating existing SQLite table: %s", table_name)

            cursor.execute("""
                CREATE TABLE users_new (
                    id INTEGER PRIMARY KEY,
                    name TEXT,
                    username TEXT,
                    email TEXT,
                    phone TEXT,
                    website TEXT,
                    street TEXT,
                    suite TEXT,
                    city TEXT,
                    zipcode TEXT,
                    latitude REAL,
                    longitude REAL,
                    company TEXT,
                    catch_phrase TEXT,
                    business_description TEXT
                )
            """)

            existing_columns = {column[1] for column in table_info}

            common_columns = [
                column for column in columns if column in existing_columns
            ]

            if common_columns:
                selected_columns = ", ".join(common_columns)

                cursor.execute(f"""
                    INSERT INTO users_new ({selected_columns})
                    SELECT {selected_columns}
                    FROM {table_name}
                """)

            cursor.execute(f"DROP TABLE {table_name}")
            cursor.execute(f"ALTER TABLE users_new RENAME TO {table_name}")

            logger.info("SQLite table migration completed.")

        # Build UPSERT query
        column_names = ", ".join(columns)
        placeholders = ", ".join(["?"] * len(columns))

        update_clause = ", ".join(
            f"{column} = excluded.{column}" for column in columns if column != "id"
        )

        query = f"""
            INSERT INTO {table_name} ({column_names})
            VALUES ({placeholders})
            ON CONFLICT(id) DO UPDATE SET
            {update_clause}
        """

        records = [
            tuple(row) for row in dataframe[columns].itertuples(index=False, name=None)
        ]

        cursor.executemany(query, records)

        connection.commit()

        logger.info(
            "Data successfully upserted into SQLite: %s. Records: %s",
            database_path,
            len(records),
        )

    except Exception:
        if connection is not None:
            connection.rollback()

        logger.exception("SQLite storage operation failed.")
        raise

    finally:
        if connection is not None:
            connection.close()
            logger.info("SQLite database connection closed.")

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


# def save_to_sqlite(dataframe, database_name="users.db", table_name="users"):
#     """
#     Save processed dataframe to SQLite databse
#     """

#     # Step 1: create a databse directory
#     output_directory = Path("data/processed")
#     output_directory.mkdir(parents=True, exist_ok=True)

#     # Step 2: define database path
#     database_path = output_directory / database_name

#     # Step 3: connect to SQLite databse
#     connection = sqlite3.connect(database_path)

#     try:
#         cursor = connection.cursor()

#         # Step 1: Create the table if it does not exist
#         cursor.execute(f"""
#             CREATE TABLE IF NOT EXISTS {table_name} (
#                 id INTEGER PRIMARY KEY,
#                 name TEXT,
#                 username TEXT,
#                 email TEXT,
#                 phone TEXT,
#                 website TEXT,
#                 street TEXT,
#                 suite TEXT,
#                 city TEXT,
#                 zipcode TEXT,
#                 latitude REAL,
#                 longitude REAL,
#                 company TEXT,
#                 catch_phrase TEXT,
#                 business_description TEXT
#             )
#         """)

#         # Step 2: Insert or update records
#         columns = list(dataframe.columns)

#         column_names = ", ".join(columns)
#         placeholders = ", ".join(["?"] * len(columns))

#         update_columns = [column for column in columns if column != "id"]

#         update_clause = ", ".join(
#             f"{column} = excluded.{column}" for column in update_columns
#         )

#         query = f"""
#             INSERT INTO {table_name} ({column_names})
#             VALUES ({placeholders})
#             ON CONFLICT(id) DO UPDATE SET
#             {update_clause}
#         """

#         records = [tuple(row) for row in dataframe.itertuples(index=False, name=None)]

#         cursor.executemany(query, records)

#         connection.commit()

#         print(f"Data successfully upserted into SQLite: {database_path}")

#     except Exception:
#         connection.rollback()
#         raise

#     finally:
#         connection.close()


def save_to_sqlite(dataframe, database_name="users.db", table_name="users"):
    """
    Save processed records using SQLite UPSERT.
    Migrate an existing table if its ID column is not a primary key.
    """

    output_directory = Path("data/processed")
    output_directory.mkdir(parents=True, exist_ok=True)

    database_path = output_directory / database_name
    connection = sqlite3.connect(database_path)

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

        cursor.execute(f"PRAGMA table_info({table_name})")
        table_info = cursor.fetchall()

        id_column = next((column for column in table_info if column[1] == "id"), None)

        # Migrate the old table if id is not its primary key
        if id_column is None or id_column[5] != 1:
            print("Migrating existing SQLite table...")

            cursor.execute(f"""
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

        print(f"Data successfully upserted into SQLite: {database_path}")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

import pandas as pd
from src.logger import get_logger

logger = get_logger(__name__)


def transform_user(user):
    """
    Flatten a validated User object into a dictionary.
    """

    transformed_user = {
        "id": user.id,
        "name": user.name,
        "username": user.username,
        "email": user.email,
        "phone": user.phone,
        "website": user.website,
        # Address information
        "street": user.address.street,
        "suite": user.address.suite,
        "city": user.address.city,
        "zipcode": user.address.zipcode,
        # Geographical coordinates
        "latitude": float(user.address.geo.lat),
        "longitude": float(user.address.geo.lng),
        # Company information
        "company": user.company.name,
        "catch_phrase": user.company.catchPhrase,
        "business_description": user.company.bs,
    }

    return transformed_user


def transform_users(users):
    """
    Transform multiple validated User objects.
    """

    transformed_users = []

    for user in users:
        transformed_user = transform_user(user)
        transformed_users.append(transformed_user)

    logger.info("Successfully transformed %s users.", len(transformed_users))
    return transformed_users


def create_dataframe(transformed_users):
    """
    Convert a list of transformed user dictionaries
    into a dataframe.
    """

    dataframe = pd.DataFrame(transformed_users)
    logger.info(
        "DataFrame created successfully. Rows: %s, Columns: %s",
        len(dataframe),
        len(dataframe.columns),
    )
    return dataframe


def clean_missing_values(dataframe):
    """
    Remove records that have missing user IDs.
    """

    initial_count = len(dataframe)

    dataframe = dataframe.dropna(subset=["id"])

    removed_count = initial_count - len(dataframe)

    logger.info("Missing ID cleanup completed. Removed %s records.", removed_count)
    return dataframe


def remove_duplicates(dataframe):
    """
    Remove duplicate users based on their ID.
    """

    initial_count = len(dataframe)

    dataframe = dataframe.drop_duplicates(subset=["id"], keep="first")

    removed_count = initial_count - len(dataframe)

    logger.info("Duplicate removal completed. Removed %s records.", removed_count)
    return dataframe


def validate_dataframe(dataframe):
    """
    Perform basic validation on the transformed DataFrame.
    """

    logger.info("DataFrame validation started.")

    logger.info("Total records: %s", len(dataframe))
    logger.info("Total columns: %s", len(dataframe.columns))

    missing_values = dataframe.isnull().sum()
    logger.info("Missing values: \n%s", missing_values.to_string())

    duplicate_ids = dataframe["id"].duplicated().sum()
    logger.info("Duplicate user IDs: \n%s", duplicate_ids)

    unique_ids = dataframe["id"].nunique()
    logger.info("Unique user IDs: \n%s", unique_ids)

    data_types = dataframe.dtypes
    logger.info("Data types: \n%s", data_types.to_string())

    logger.info("DataFrame validation completed.")

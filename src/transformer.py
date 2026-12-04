import pandas as pd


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

    return transformed_users


def create_dataframe(transformed_users):
    """
    Convert a list of transformed user dictionaries
    into a dataframe.
    """

    dataframe = pd.DataFrame(transformed_users)
    return dataframe


def clean_missing_values(dataframe):
    """
    Remove records that have missing user IDs.
    """

    dataframe = dataframe.dropna(subset=["id"])
    return dataframe


def remove_duplicates(dataframe):
    """
    Remove duplicate users based on their ID.
    """

    dataframe = dataframe.drop_duplicates(subset=["id"], keep="first")
    return dataframe


def validate_dataframe(dataframe):
    """
    Perform basic validation on the transformed DataFrame.
    """

    print("\nTotal records:", len(dataframe))
    print("Total columns:", len(dataframe.columns))

    print("\nMissing values:")
    print(dataframe.isnull().sum())

    print("\nDuplicate user IDs:")
    print(dataframe["id"].duplicated().sum())

    print("\nUnique user IDs:")
    print(dataframe["id"].nunique())

    print("\nData types:")
    print(dataframe.dtypes)

import pytest
import pandas as pd
from src.validator import validate_user
from src.transformer import (
    transform_user,
    transform_users,
    create_dataframe,
    clean_missing_values,
    remove_duplicates,
    validate_dataframe,
)


# Reusable valid user data.
# We first validate this data to create the User object
# expected by transform_user().
@pytest.fixture
def valid_user():
    user_data = {
        "id": 1,
        "name": "Leanne Graham",
        "username": "Bret",
        "email": "leanne@example.com",
        "address": {
            "street": "Kulas Light",
            "suite": "Apt. 556",
            "city": "Gwenborough",
            "zipcode": "92998-3874",
            "geo": {"lat": "-37.3159", "lng": "81.1496"},
        },
        "phone": "1-770-736-8031",
        "website": "hildegard.org",
        "company": {
            "name": "Romaguera-Crona",
            "catchPhrase": "Multi-layered client-server neural-net",
            "bs": "harness real-time e-markets",
        },
    }

    return validate_user(user_data)


# 1. TRANSFORM SINGLE USER
def test_transform_user(valid_user):
    """
    Verify that a validated User object is flattened into a dictionary.
    """

    result = transform_user(valid_user)

    # Confirm that the result is a dictionary.
    assert isinstance(result, dict)

    # Verify normal user fields.
    assert result["id"] == 1
    assert result["name"] == "Leanne Graham"
    assert result["email"] == "leanne@example.com"

    # Verify flattened address fields.
    assert result["street"] == "Kulas Light"
    assert result["city"] == "Gwenborough"

    # Verify geographical coordinates are converted to floats.
    assert result["latitude"] == -37.3159
    assert result["longitude"] == 81.1496

    # Verify flattened company fields.
    assert result["company"] == "Romaguera-Crona"
    assert result["catch_phrase"] == "Multi-layered client-server neural-net"

    # Verify the total number of output fields.
    assert len(result) == 15


# 2. TRANSFORM MULTIPLE USERS
def test_transform_users(valid_user):
    """
    Verify that multiple User objects are transformed into dictionaries.
    """

    # Create three User objects with different IDs.
    users = [
        valid_user.model_copy(update={"id": 1}),
        valid_user.model_copy(update={"id": 2}),
        valid_user.model_copy(update={"id": 3}),
    ]

    result = transform_users(users)

    # Verify that all three users were transformed.
    assert len(result) == 3

    # Verify that the transformed records are dictionaries.
    assert all(isinstance(user, dict) for user in result)

    # Verify that user IDs are preserved.
    assert [user["id"] for user in result] == [1, 2, 3]


# 3. TRANSFORM EMPTY USER LIST
def test_transform_users_empty_list():
    """
    Verify that an empty list returns an empty transformed list.
    """

    result = transform_users([])

    assert result == []


# 4. CREATE DATAFRAME
def test_create_dataframe():
    """
    Verify that transformed user dictionaries are converted into a DataFrame.
    """

    transformed_users = [{"id": 1, "name": "User One"}, {"id": 2, "name": "User Two"}]

    result = create_dataframe(transformed_users)

    # Verify that the result is a Pandas DataFrame.
    assert isinstance(result, pd.DataFrame)

    # Verify the number of rows and columns.
    assert len(result) == 2
    assert len(result.columns) == 2

    # Verify the DataFrame column names.
    assert list(result.columns) == ["id", "name"]


# 5. CREATE EMPTY DATAFRAME
def test_create_dataframe_empty_list():
    """
    Verify that an empty input produces an empty DataFrame.
    """

    result = create_dataframe([])

    assert isinstance(result, pd.DataFrame)
    assert result.empty


# 6. CLEAN MISSING USER IDs
def test_clean_missing_values():
    """
    Verify that records with missing IDs are removed.
    """

    dataframe = pd.DataFrame(
        [
            {"id": 1, "name": "User One"},
            {"id": None, "name": "User Two"},
            {"id": 3, "name": "User Three"},
        ]
    )

    result = clean_missing_values(dataframe)

    # Only records with valid IDs should remain.
    assert len(result) == 2

    # Verify that no missing IDs remain.
    assert result["id"].isnull().sum() == 0

    # Verify that the correct records remain.
    assert result["id"].tolist() == [1.0, 3.0]


# 7. REMOVE DUPLICATE USERS
def test_remove_duplicates():
    """
    Verify that duplicate records are removed based on user ID.
    """

    dataframe = pd.DataFrame(
        [
            {"id": 1, "name": "User One"},
            {"id": 2, "name": "User Two"},
            {"id": 1, "name": "Duplicate User One"},
        ]
    )

    result = remove_duplicates(dataframe)

    # Only two unique user IDs should remain.
    assert len(result) == 2

    # Verify that each user ID appears only once.
    assert result["id"].is_unique

    # Verify that the first occurrence is preserved.
    assert result.loc[result["id"] == 1, "name"].iloc[0] == "User One"


# 8. REMOVE DUPLICATES FROM EMPTY DATAFRAME
def test_remove_duplicates_empty_dataframe():
    """
    Verify that duplicate removal handles an empty DataFrame.
    """

    dataframe = pd.DataFrame(columns=["id", "name"])

    result = remove_duplicates(dataframe)

    assert result.empty


# 9. VALIDATE DATAFRAME
def test_validate_dataframe(caplog):
    """
    Verify that DataFrame validation executes and logs its diagnostics.
    """

    dataframe = pd.DataFrame(
        [{"id": 1, "name": "User One"}, {"id": 2, "name": "User Two"}]
    )

    # Capture INFO-level logs generated by validate_dataframe().
    with caplog.at_level("INFO"):
        result = validate_dataframe(dataframe)

    # The function performs logging and does not return a value.
    assert result is None

    # Verify that expected diagnostic information was logged.
    assert "DataFrame validation started." in caplog.text
    assert "Total records: 2" in caplog.text
    assert "Total columns: 2" in caplog.text
    assert "Duplicate user IDs: " in caplog.text
    assert "Unique user IDs: " in caplog.text
    assert "DataFrame validation completed." in caplog.text


# 10. VALIDATE DATAFRAME WITH DUPLICATES
def test_validate_dataframe_with_duplicates(caplog):
    """
    Verify that DataFrame validation reports duplicate user IDs.
    """

    dataframe = pd.DataFrame(
        [
            {"id": 1, "name": "User One"},
            {"id": 1, "name": "Duplicate User One"},
            {"id": 2, "name": "User Two"},
        ]
    )

    with caplog.at_level("INFO"):
        validate_dataframe(dataframe)

    # One duplicate ID should be reported.
    assert "Duplicate user IDs:" in caplog.text
    assert "1" in caplog.text

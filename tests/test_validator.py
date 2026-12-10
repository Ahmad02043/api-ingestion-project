import pytest
from src.validator import validate_user, validate_users, User


# Reusable valid user data for our tests.
# Each test can modify a copy without affecting the original data.
@pytest.fixture
def valid_user_data():
    return {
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


# 1. VALID USER
def test_validate_user_success(valid_user_data):
    """
    Verify that valid user data is converted into a Pydantic User object.
    """

    result = validate_user(valid_user_data)

    # Confirm that validation returns a User model.
    assert isinstance(result, User)

    # Confirm that important fields retain their expected values.
    assert result.id == 1
    assert result.name == "Leanne Graham"
    assert result.address.city == "Gwenborough"


# 2. MISSING REQUIRED FIELD
def test_validate_user_missing_required_field(valid_user_data):
    """
    Verify that validation fails when a required field is missing.
    """

    # Remove a required field from the user data.
    invalid_data = valid_user_data.copy()
    del invalid_data["email"]

    result = validate_user(invalid_data)

    # Invalid data should return None.
    assert result is None


# 3. INVALID NESTED FIELD
def test_validate_user_invalid_nested_field(valid_user_data):
    """
    Verify that invalid nested address data fails validation.
    """

    # Change the nested geographical data to an invalid value.
    invalid_data = valid_user_data.copy()
    invalid_data["address"]["geo"]["lat"] = None

    result = validate_user(invalid_data)

    # Validation should fail because latitude is required to be a string.
    assert result is None


# 4. EMPTY USER DATA
def test_validate_user_empty_data():
    """
    Verify that an empty dictionary fails validation.
    """

    result = validate_user({})

    assert result is None


# 5. VALIDATE MULTIPLE USERS
def test_validate_users_success(valid_user_data):
    """
    Verify that validate_users() correctly validates multiple valid records.
    """

    # Create three user records with different IDs.
    users_data = [
        {**valid_user_data, "id": 1},
        {**valid_user_data, "id": 2},
        {**valid_user_data, "id": 3},
    ]

    valid_users, invalid_users = validate_users(users_data)

    # All three records should be valid.
    assert len(valid_users) == 3
    assert len(invalid_users) == 0


# 6. SEPARATE VALID AND INVALID USERS
def test_validate_users_separates_valid_and_invalid(valid_user_data):
    """
    Verify that valid and invalid records are placed in separate lists.
    """

    # Create two valid records and one invalid record.
    invalid_user = {**valid_user_data, "id": 3}
    del invalid_user["email"]

    users_data = [
        {**valid_user_data, "id": 1},
        {**valid_user_data, "id": 2},
        invalid_user,
    ]

    valid_users, invalid_users = validate_users(users_data)

    # Verify that records are separated correctly.
    assert len(valid_users) == 2
    assert len(invalid_users) == 1

    # Verify that the invalid record is preserved in its original form.
    assert invalid_users[0]["id"] == 3
    assert "email" not in invalid_users[0]


# 7. EMPTY USER LIST
def test_validate_users_empty_list():
    """
    Verify that an empty input returns two empty lists.
    """

    valid_users, invalid_users = validate_users([])

    assert valid_users == []
    assert invalid_users == []

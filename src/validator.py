from pydantic import BaseModel, ValidationError
from src.logger import get_logger

logger = get_logger(__name__)


# 1. Validate geographical coordinates
class Geo(BaseModel):
    lat: str
    lng: str


# 2. Validate address information
class Address(BaseModel):
    street: str
    suite: str
    city: str
    zipcode: str
    geo: Geo


# 3. Validate company information
class Company(BaseModel):
    name: str
    catchPhrase: str
    bs: str


# 4. Validate complete user information
class User(BaseModel):
    id: int
    name: str
    username: str
    email: str
    address: Address
    phone: str
    website: str
    company: Company


def validate_user(user_data):
    """
    validate a single user data
    """

    try:
        return User(**user_data)

    except ValidationError as error:
        logger.warning(
            "User validation failed. User ID: %s. Error: %s",
            user_data.get("id", "Unknown"),
            error,
        )
        return None


def validate_users(users_data):
    """
    validate multiple useres data
    separate valid users from unvalid users
    """

    valid_users = []
    invalid_users = []

    for user in users_data:
        validated_user = validate_user(user)

        if validated_user is not None:
            valid_users.append(validated_user)
        else:
            invalid_users.append(user)

    return valid_users, invalid_users

import requests

API_URL = "https://jsonplaceholder.typicode.com/users"


def fetch_users():
    """
    Fetch user records from JSONPlaceholder API.
    """

    try: 
        response = requests.get(API_URL, timeout=30)
        response.raise_for_status()
        users = response.json()
        return users
    
    except requests.exceptions.RequestException as e:
        print(f"API request failed: {e}")
        return None
# mock_project/auth.py
import database  # <-- Dependency
import utils     # <-- Dependency

def login(user, password):
    database.connect()
    print(f"Logging in at {utils.get_timestamp()}")
    return True
# mock_project/payment.py
import auth      # <-- Dependency
import database  # <-- Dependency

def process_payment(amount):
    if auth.login("admin", "123"):
        database.query("INSERT INTO payments...")
        print(f"Charged {amount}")
        
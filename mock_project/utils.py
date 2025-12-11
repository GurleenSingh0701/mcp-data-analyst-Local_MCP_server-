# mock_project/utils.py
import datetime

def get_timestamp():
    return datetime.datetime.now()

def format_currency(amount):
    return f"${amount:.2f}"
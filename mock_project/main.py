# mock_project/main.py
import auth      # <-- Dependency
import payment   # <-- Dependency
import utils     # <-- Dependency

def run_app():
    print(utils.format_currency(100))
    payment.process_payment(100)
    auth.login("user", "pass")

if __name__ == "__main__":
    run_app()
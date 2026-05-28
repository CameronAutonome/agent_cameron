import os
from pathlib import Path
from server.db_manager import DBManager

def test_sandbox_mode():
    repo_root = Path(".").absolute()

    # 1. Test with SBOX_MODE=1
    os.environ["SBOX_MODE"] = "1"
    db_manager_sbox = DBManager(repo_root)
    user = db_manager_sbox.update_user_profile("Bella", nickname="Sandbox Bella")

    test_db_path = repo_root / "server" / "cameron_test.db"
    print(f"Checking for test DB at {test_db_path}...")
    if test_db_path.exists():
        print("SUCCESS: Sandbox DB created.")
    else:
        print("FAILURE: Sandbox DB NOT created.")
        return False

    # 2. Test with SBOX_MODE=0 (Production)
    os.environ["SBOX_MODE"] = "0"
    db_manager_prod = DBManager(repo_root)
    prod_user = db_manager_prod.get_user_profile("Bella")

    if prod_user and prod_user.nickname == "Sandbox Bella":
        print("FAILURE: Production DB was contaminated!")
        return False
    else:
        print("SUCCESS: Production DB remains clean.")

    print("\nSandbox Mode Test Passed!")
    return True

if __name__ == "__main__":
    try:
        test_sandbox_mode()
    except Exception as e:
        print(f"Test failed with exception: {e}")
        exit(1)

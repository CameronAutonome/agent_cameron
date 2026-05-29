import requests
import sys

API_URL = "http://localhost:8000/health" # Adjust port if different

def check_backend():
    print(f"Checking backend health at {API_URL}...")
    try:
        response = requests.get(API_URL, timeout=5)
        if response.status_status == 200:
            print("[✓] Backend is ALIVE and responding.")
            print(f"Response: {response.json()}")
        else:
            print(f"[!] Backend returned status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("[X] CONNECTION FAILED: Is the FastAPI server running?")
    except requests.exceptions.Timeout:
        print("[X] TIMEOUT: Backend is hung. Possible deadlock in Life-Sync Engine.")
    except Exception as e:
        print(f"[?] Unexpected error: {e}")

if __name__ == "__main__":
    check_backend()
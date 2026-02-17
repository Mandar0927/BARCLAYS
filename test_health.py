import requests
import time

def test_health():
    url = "http://127.0.0.1:8085/health"
    print(f"Checking health at {url}...")
    try:
        response = requests.get(url, timeout=5)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_health()

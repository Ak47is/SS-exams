import requests
import time
import sys

def test_endpoint():
    try:
        time.sleep(2)  # Wait for server to start
        response = requests.get('http://127.0.0.1:8000/test')
        print(f"Status code: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    test_endpoint()
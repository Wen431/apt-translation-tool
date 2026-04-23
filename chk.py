import requests
try:
    r = requests.get("http://localhost:8899/health", timeout=5)
    print(f"Server: {r.status_code}")
except Exception as e:
    print(f"Server not ready: {e}")

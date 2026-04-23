import requests
try:
    r = requests.get("http://localhost:9000/health", timeout=2)
    print("Port 9000:", r.status_code)
except:
    print("Port 9000: not running")

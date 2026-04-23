import requests
for p in [8899, 9001, 9000]:
    try:
        r = requests.get(f"http://localhost:{p}/health", timeout=1)
        print(f"Port {p}: {r.status_code}")
    except:
        print(f"Port {p}: DOWN")

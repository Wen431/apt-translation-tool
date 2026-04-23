import requests
ports = [9001, 9000, 8888, 9999, 7777, 8999]
for p in ports:
    try:
        r = requests.get(f"http://localhost:{p}/health", timeout=1)
        print(f"Port {p}: {r.status_code}")
    except:
        print(f"Port {p}: DOWN")

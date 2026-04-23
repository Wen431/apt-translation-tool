import requests
for p in [8899, 9001, 9000, 8888, 9999, 7777]:
    try:
        r = requests.get(f"http://localhost:{p}/health", timeout=1)
        print(f"Port {p}: {r.status_code} - {r.json().get('message','')[:30]}")
    except:
        print(f"Port {p}: DOWN")

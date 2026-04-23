import requests
r = requests.get("http://localhost:9001/health", timeout=2)
print("Health:", r.status_code, r.text)
r2 = requests.get("http://localhost:9001/", timeout=2)
print("Root:", r2.status_code, len(r2.text), "chars")

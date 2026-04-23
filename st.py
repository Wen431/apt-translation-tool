import requests
r = requests.get("http://localhost:8899/api/status", timeout=5)
d = r.json()
print(f"Running: {d.get('is_running')}")
print(f"Progress: {d.get('progress')}")
print(f"Error: {d.get('error')}")
print(f"Logs: {d.get('logs')[-3:] if d.get('logs') else 'None'}")

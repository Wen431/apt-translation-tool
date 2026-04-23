import requests
BASE = "http://localhost:8899"
for name, url in [
    ("Health", "/health"),
    ("Files", "/api/files"),
    ("Status", "/api/status"),
]:
    r = requests.get(f"{BASE}{url}", timeout=3)
    print(f"{name}: {r.status_code}")

r = requests.get(f"{BASE}/api/columns?file_path=correct_big_test.csv", timeout=30)
print(f"Columns: {r.status_code}")

r = requests.get(f"{BASE}/api/preview?file_path=correct_big_test.csv&preview_rows=5", timeout=30)
print(f"Preview: {r.status_code}")

r = requests.post(f"{BASE}/api/run", timeout=5, json={})
print(f"Run: {r.status_code}")

r = requests.post(f"{BASE}/api/open_folder", timeout=5, json={})
print(f"Open Folder: {r.status_code}")

import requests
print("Testing API...")
try:
    r = requests.get("http://localhost:3000/api/files", timeout=5)
    print("Status:", r.status_code)
    data = r.json()
    print("Items count:", len(data.get("items", []))
    print("First file:", data.get("items", [{}])[0].get("name", "N/A")
except Exception as e:
    print("Error:", e)

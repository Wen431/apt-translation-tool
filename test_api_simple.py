import requests

print("Testing API...")
try:
    r = requests.get("http://localhost:3000/api/files", timeout=5)
    print("Status:", r.status_code)
    data = r.json()
    items = data.get("items", [])
    print("Items count:", len(items))
    if items:
        print("First file:", items[0].get("name", "N/A"))
except Exception as e:
    print("Error:", e)

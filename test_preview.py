import requests
url = "http://localhost:3000/api/preview"
params = {"file_path": "correct_big_test.csv", "preview_rows": 5}
response = requests.get(url, params=params)
data = response.json()
print("Status:", response.status_code)
print("Columns:", data.get("columns"))

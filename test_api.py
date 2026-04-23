import requests
r = requests.post('http://localhost:8001/translate/batch', json={'texts': ['Hello World', 'Test message', 'Unknown word xyz']})
print(r.json())
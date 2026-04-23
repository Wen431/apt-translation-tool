import requests
r = requests.post('http://localhost:8001/translate/batch', json={'texts': ['Teaching Assistant at Geneva Academy', 'Request to connect with members', 'International Humanitarian Law', 'This is a test message']})
print(r.json())
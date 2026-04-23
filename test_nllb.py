import requests
r = requests.post('http://localhost:8001/translate/batch', json={
    'texts': ['Hello World', 'Teaching Assistant', 'International Humanitarian Law'],
    'source_lang': 'eng_Latn',
    'target_lang': 'zho_Hans'
})
print(r.json())
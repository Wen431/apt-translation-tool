import requests
r = requests.get("http://localhost:8899/static/script.js", timeout=3)
print("var isHidden:", "var isHidden" in r.text)
r2 = requests.get("http://localhost:8899/", timeout=3)
print("div match:", r2.text.count("<div") == r2.text.count("</div>"))

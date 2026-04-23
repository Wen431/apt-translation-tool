import requests
r = requests.get("http://localhost:8899/static/script.js", timeout=3)
print("2.0.8:", "2.0.8" in r.text)
print("addEventListener toggleTips:", "toggleBtn.addEventListener('click', window.toggleTips)" in r.text)
print("var isHidden:", "var isHidden" in r.text)

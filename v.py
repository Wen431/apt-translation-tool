import requests
r = requests.get("http://localhost:8899/static/script.js", timeout=3)
js = r.text
print(f"8899 JS: has 'var isHidden' = {'var isHidden' in js}")
print(f"8899 JS: has old bug = {'!content.style.display' in js}")

r2 = requests.get("http://localhost:8899/", timeout=3)
html = r2.text
opens = html.count('<div')
closes = html.count('</div>')
print(f"8899 HTML: divs {opens} vs {closes}, diff={opens-closes}")

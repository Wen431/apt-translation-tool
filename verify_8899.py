import requests
r = requests.get("http://localhost:8899/static/script.js", timeout=3)
js = r.text
print(f"JS length: {len(js)}")
print(f"Has 'var isHidden': {'var isHidden' in js}")
print(f"Has old bug '!content.style.display': {'!content.style.display' in js}")
print(f"Version: {[l for l in js.split(chr(10)) if 'SCRIPT_VERSION' in l][0] if 'SCRIPT_VERSION' in js else 'N/A'}")

r2 = requests.get("http://localhost:8899/", timeout=3)
html = r2.text
opens = html.count('<div')
closes = html.count('</div>')
print(f"\nHTML divs: {opens} open, {closes} close, diff={opens-closes}")
print(f"Script version in HTML: {html.split('script.js?v=')[-1].split('\"')[0] if 'script.js?v=' in html else 'N/A'}")

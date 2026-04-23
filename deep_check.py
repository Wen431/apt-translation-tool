import requests

r = requests.get("http://localhost:9001/", timeout=3)
html = r.text

print("=== HTML CHECK ===")
print(f"Length: {len(html)}")
print(f"Has toggleTipsBtn: {'toggleTipsBtn' in html}")
print(f"Has onclick toggleTipsDirect: {'toggleTipsDirect()' in html}")
print(f"Has script.js: {'script.js' in html}")
print(f"Script version: {html.split('script.js?v=')[-1].split('\"')[0] if 'script.js?v=' in html else 'NOT FOUND'}")

print()
r2 = requests.get("http://localhost:9001/static/script.js", timeout=3)
js = r2.text

print("=== JS CHECK ===")
print(f"Length: {len(js)}")
print(f"Version line: {[l for l in js.split(chr(10)) if 'SCRIPT_VERSION' in l]}")
print(f"Has window.toggleTips: {'window.toggleTips' in js}")
print(f"Has window.toggleTipsDirect: {'window.toggleTipsDirect' in js}")
print(f"Has DOMContentLoaded: {'DOMContentLoaded' in js}")

print()
print("=== CHECK IF toggleTipsDirect IS AT GLOBAL SCOPE ===")
lines = js.split('\n')
in_function = 0
for i, line in enumerate(lines):
    if 'window.toggleTipsDirect' in line:
        print(f"Line {i+1}: {line.strip()}")
    if 'window.toggleTips' in line and 'Direct' not in line:
        print(f"Line {i+1}: {line.strip()}")

print()
print("=== CHECK FOR JS ERRORS ===")
print(f"Has syntax issue with </div>: {'</div>' in js}")
print(f"Last 3 lines of JS:")
for l in lines[-3:]:
    print(f"  {l}")

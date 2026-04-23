import requests
r = requests.get("http://localhost:9001/static/script.js", timeout=3)
js = r.text
print(f"JS length: {len(js)}")
print(f"Has toggleTipsDirect: {'window.toggleTipsDirect' in js}")

lines = js.split('\n')
for i, line in enumerate(lines):
    if 'toggleTipsDirect' in line:
        print(f"Line {i+1}: {line.strip()}")
    if 'toggleTips ' in line and 'Direct' not in line and 'function' in line:
        print(f"Line {i+1}: {line.strip()}")

print(f"Last line: {lines[-1].strip()}")
print(f"Second last: {lines[-2].strip()}")

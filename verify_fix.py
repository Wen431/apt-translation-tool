import requests, time

# Check JS fix
r = requests.get("http://localhost:8899/static/script.js", timeout=3)
js = r.text
print(f"JS has 'var isHidden': {'var isHidden' in js}")
print(f"JS has old bug: {'!content.style.display' in js}")
print(f"JS version: 2.0.7" if '2.0.7' in js else "JS version: OLD!")

# Check HTML
r2 = requests.get("http://localhost:8899/", timeout=3)
html = r2.text
print(f"HTML divs: {html.count('<div')} vs {html.count('</div>')}")
print(f"HTML script: 2.0.7" if '2.0.7' in html else "HTML script: OLD!")

# Test API speed
t0 = time.time()
r3 = requests.get("http://localhost:8899/api/columns?file_path=correct_big_test.csv", timeout=30)
t1 = time.time()
print(f"\nColumns API: {r3.status_code} in {t1-t0:.2f}s")

t0 = time.time()
r4 = requests.get("http://localhost:8899/api/preview?file_path=correct_big_test.csv&preview_rows=5", timeout=30)
t1 = time.time()
print(f"Preview API: {r4.status_code} in {t1-t0:.2f}s")
if r4.status_code == 200:
    d = r4.json()
    print(f"Preview rows: {d.get('preview_rows')}, total: {d.get('total_rows')}")

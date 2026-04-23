import requests, time, json

BASE = "http://localhost:8899"
results = []

def test(name, method, url, expected=200, timeout=30):
    t0 = time.time()
    try:
        if method == "GET":
            r = requests.get(f"{BASE}{url}", timeout=timeout)
        else:
            r = requests.post(f"{BASE}{url}", timeout=timeout, json={})
        elapsed = time.time() - t0
        ok = r.status_code == expected
        status = "OK" if ok else f"FAIL({r.status_code})"
        results.append((name, status, f"{elapsed:.2f}s"))
        detail = ""
        if ok:
            try:
                d = r.json()
                if isinstance(d, dict):
                    keys = list(d.keys())[:5]
                    detail = f" keys={keys}"
                    if 'columns' in d:
                        detail += f" cols={len(d['columns'])}"
                    if 'total_rows' in d:
                        detail += f" rows={d['total_rows']}"
                    if 'sample_data' in d:
                        detail += f" data={len(d['sample_data'])}rows"
                    if 'items' in d:
                        detail += f" files={len(d['items'])}"
            except:
                pass
        else:
            detail = f" {r.text[:100]}"
        print(f"  [{status}] {name}: {elapsed:.2f}s{detail}")
        return r
    except Exception as e:
        elapsed = time.time() - t0
        results.append((name, f"ERROR", f"{elapsed:.2f}s"))
        print(f"  [ERROR] {name}: {e}")
        return None

print("=" * 60)
print("1. API Endpoints")
print("-" * 40)

test("Health", "GET", "/health")
test("Homepage", "GET", "/")
test("Static JS", "GET", "/static/script.js")
test("Static CSS", "GET", "/static/style.css")
test("Files API", "GET", "/api/files")
test("Columns API", "GET", "/api/columns?file_path=correct_big_test.csv")
test("Preview API", "GET", "/api/preview?file_path=correct_big_test.csv&preview_rows=5")
test("Status API", "GET", "/api/status")
test("Run API", "POST", "/api/run")

print()
print("2. Frontend Integrity")
print("-" * 40)

r = requests.get(f"{BASE}/", timeout=5)
html = r.text
divs_open = html.count('<div')
divs_close = html.count('</div>')
print(f"  HTML: {len(html)} chars, <div>={divs_open} </div>={divs_close} match={divs_open==divs_close}")
print(f"  Script version: {html.split('script.js?v=')[-1].split('\"')[0] if 'script.js?v=' in html else 'N/A'}")

r2 = requests.get(f"{BASE}/static/script.js", timeout=5)
js = r2.text
print(f"  JS: {len(js)} chars")
print(f"  toggleTips fix (var isHidden): {'var isHidden' in js}")
print(f"  No double-bind: {'toggleBtn.addEventListener' not in js}")
print(f"  Version 2.0.8: {'2.0.8' in js}")

# Check all required window functions
funcs = ['toggleTips', 'toggleTipsDirect', 'previewFile', 'startPipeline',
         'loadFiles', 'showHelp', 'hideHelpModal', 'hidePreviewModal',
         'refreshPreview', 'renderFieldCheckboxes', 'renderPreviewTable',
         'updateSelectedFiles', 'clearSelection', 'toggleSelectAll',
         'selectAllFields', 'deselectAllFields', 'selectAllPipelineFields',
         'deselectAllPipelineFields', 'addOrUpdateLog', 'pollStatus']
missing = [f for f in funcs if f'window.{f}' not in js]
if missing:
    print(f"  MISSING functions: {missing}")
else:
    print(f"  All {len(funcs)} window functions present")

r3 = requests.get(f"{BASE}/static/style.css", timeout=5)
css = r3.text
print(f"  CSS: {len(css)} chars")

print()
print("3. Translation")
print("-" * 40)

r = test("Translate Single", "POST", "/translate/single")
if r and r.status_code == 200:
    d = r.json()
    print(f"  Response keys: {list(d.keys())[:5]}")

print()
print("4. Task Pipeline & Results")
print("-" * 40)

r = requests.get(f"{BASE}/api/status", timeout=5)
d = r.json()
print(f"  Status: running={d.get('is_running')}, progress={d.get('progress')}")

# Check if CSV files exist
import os
csv_files = [f for f in os.listdir('.') if f.endswith('.csv')]
print(f"  CSV files in dir: {csv_files[:5]}")

# Check output directory
output_dirs = [d for d in os.listdir('.') if 'output' in d.lower() or 'result' in d.lower()]
print(f"  Output directories: {output_dirs if output_dirs else 'None found'}")

# Check /api/open_folder endpoint
has_open_folder = any("open_folder" in line for line in open('final_integrated_server.py', 'r', encoding='utf-8').readlines())
print(f"  Has /api/open_folder: {has_open_folder}")

print()
print("=" * 60)
print("SUMMARY")
print("-" * 40)
for name, status, timing in results:
    icon = "OK" if status == "OK" else status
    print(f"  [{icon}] {name} ({timing})")

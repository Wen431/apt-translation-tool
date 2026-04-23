import requests, time

BASE = "http://localhost:8899"
print("FINAL VERIFICATION")
print("=" * 50)

tests = [
    ("Health", "GET", "/health"),
    ("Homepage", "GET", "/"),
    ("Static JS", "GET", "/static/script.js"),
    ("Static CSS", "GET", "/static/style.css"),
    ("Files API", "GET", "/api/files"),
    ("Columns API", "GET", "/api/columns?file_path=correct_big_test.csv"),
    ("Preview API", "GET", "/api/preview?file_path=correct_big_test.csv&preview_rows=5"),
    ("Status API", "GET", "/api/status"),
    ("Run API", "POST", "/api/run"),
    ("Open Folder", "POST", "/api/open_folder"),
]

all_ok = True
for name, method, url in tests:
    try:
        if method == "GET":
            r = requests.get(f"{BASE}{url}", timeout=30)
        else:
            r = requests.post(f"{BASE}{url}", timeout=10, json={})
        ok = r.status_code == 200
        if not ok:
            all_ok = False
        print(f"  {'OK' if ok else 'FAIL(' + str(r.status_code) + ')':>8} {name}")
    except Exception as e:
        all_ok = False
        print(f"  {'ERROR':>8} {name}: {e}")

# Translate test
try:
    r = requests.post(f"{BASE}/translate/single",
        json={"text": "Hello", "source_lang": "eng_Latn", "target_lang": "zho_Hans"}, timeout=30)
    ok = r.status_code == 200
    if not ok: all_ok = False
    detail = ""
    if ok:
        d = r.json()
        if 'translated_text' in d:
            detail = f" -> {d['translated_text']}"
    print(f"  {'OK' if ok else 'FAIL(' + str(r.status_code) + ')':>8} Translate{detail}")
except Exception as e:
    all_ok = False
    print(f"  {'ERROR':>8} Translate: {e}")

print()
print("=" * 50)
if all_ok:
    print("ALL TESTS PASSED!")
else:
    print("SOME TESTS FAILED - see above")

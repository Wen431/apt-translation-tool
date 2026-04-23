import requests

def verify():
    print("Verifying server on port 9000...")
    print("=" * 50)
    
    tests = [
        ("Health", "GET", "http://localhost:9000/health"),
        ("HTML", "GET", "http://localhost:9000/"),
        ("Files API", "GET", "http://localhost:9000/api/files"),
        ("Columns API", "GET", "http://localhost:9000/api/columns?file_path=correct_big_test.csv"),
        ("Preview API", "GET", "http://localhost:9000/api/preview?file_path=correct_big_test.csv&preview_rows=3"),
        ("Run API", "POST", "http://localhost:9000/api/run"),
        ("Status API", "GET", "http://localhost:9000/api/status"),
        ("Script.js", "GET", "http://localhost:9000/static/script.js"),
    ]
    
    for name, method, url in tests:
        try:
            if method == "GET":
                r = requests.get(url, timeout=3)
            else:
                r = requests.post(url, timeout=3)
            status = "OK" if r.status_code == 200 else f"FAIL({r.status_code})"
            print(f"  {name}: {status}")
        except Exception as e:
            print(f"  {name}: ERROR({e})")
    
    print("\n" + "=" * 50)
    print("Server URL: http://localhost:9000/")

if __name__ == "__main__":
    verify()
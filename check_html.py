import requests

r = requests.get("http://localhost:9001/", timeout=3)
html = r.text

opens = html.count('<div')
closes = html.count('</div>')
print(f"Open divs: {opens}")
print(f"Close divs: {closes}")
print(f"Diff: {opens - closes}")

if opens != closes:
    print("\nMISMATCH! HTML structure is broken.")
    
    lines = html.split('\n')
    depth = 0
    for i, line in enumerate(lines):
        o = line.count('<div')
        c = line.count('</div')
        depth += o - c
        if depth < 0:
            print(f"Line {i+1}: NEGATIVE depth! depth={depth}")
            print(f"  {line.strip()[:100]}")

print(f"\nScript tag: {[l.strip() for l in lines if 'script.js' in l]}")
print(f"Toggle button: {[l.strip() for l in lines if 'toggleTipsBtn' in l][:2]}")

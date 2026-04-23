with open("static/index.html", "r", encoding="utf-8") as f:
    lines = f.readlines()

depth = 0
for i, line in enumerate(lines):
    o = line.count('<div')
    c = line.count('</div')
    old_depth = depth
    depth += o - c
    if depth < old_depth and o == 0:
        print(f"L{i+1}: depth {old_depth}->{depth} | {line.rstrip()[:80]}")
    if depth < 0:
        print(f"  *** NEGATIVE DEPTH at line {i+1}!")
        # look backwards for the culprit
        for j in range(i, max(i-5, -1), -1):
            print(f"  L{j+1}: {lines[j].rstrip()[:80]}")
        break

with open("data/cleaned/BNS_2023.txt", "r", encoding="utf-8") as f:
    text = f.read()

import re

# Track strictly increasing section numbers 1..358
expected_sec = 1
sections_found = {}
pos = 0

while expected_sec <= 358 and pos < len(text):
    # Search for expected_sec at line start
    pattern = rf'(?:^|\n)\s*{expected_sec}\.\s*(?:\([0-9a-zA-Z]+\)|[A-Z])'
    m = re.search(pattern, text[pos:])
    if m:
        actual_pos = pos + m.start()
        sections_found[expected_sec] = actual_pos
        pos = actual_pos + len(m.group(0))
        expected_sec += 1
    else:
        # try without the lookahead
        pattern2 = rf'(?:^|\n)\s*{expected_sec}\.\s*'
        m2 = re.search(pattern2, text[pos:])
        if m2:
            actual_pos = pos + m2.start()
            sections_found[expected_sec] = actual_pos
            pos = actual_pos + len(m2.group(0))
            expected_sec += 1
        else:
            print(f"Could not find Section {expected_sec} after pos {pos}")
            expected_sec += 1

print(f"Total sections found in BNS: {len(sections_found)} / 358")

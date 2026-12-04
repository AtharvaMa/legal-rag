with open("data/cleaned/BNSS_2023.txt", "r", encoding="utf-8") as f:
    text = f.read()

import re

# In BNSS, Section 1 begins around pos 1042
p1 = text.find('1. (1) This Act may be called')
text = text[p1:]

expected_sec = 1
sections_found = {}
pos = 0

while expected_sec <= 531 and pos < len(text):
    pattern = rf'(?:^|\n)\s*{expected_sec}\.\s*(?:\([0-9a-zA-Z]+\)|[A-Z])'
    m = re.search(pattern, text[pos:])
    if m:
        actual_pos = pos + m.start()
        sections_found[expected_sec] = actual_pos
        pos = actual_pos + len(m.group(0))
        expected_sec += 1
    else:
        pattern2 = rf'(?:^|\n)\s*{expected_sec}\.\s*'
        m2 = re.search(pattern2, text[pos:])
        if m2:
            actual_pos = pos + m2.start()
            sections_found[expected_sec] = actual_pos
            pos = actual_pos + len(m2.group(0))
            expected_sec += 1
        else:
            print(f"Could not find BNSS Section {expected_sec} after pos {pos}")
            expected_sec += 1

print(f"Total sections found in BNSS: {len(sections_found)} / 531")

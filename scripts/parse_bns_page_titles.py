with open("data/cleaned/BNS_2023.txt", "r", encoding="utf-8") as f:
    text = f.read()

import re

# Find all blocks of text with 2 or more consecutive short title lines
# usually right before Gazette header or after underline
# e.g.
# Concealing
# design to
# commit
# offence...

lines = text.split("\n")
i = 0
found_titles = []
while i < len(lines):
    line = lines[i].strip()
    if "THE GAZETTE OF INDIA EXTRAORDINARY" in line:
        # look back up to 25 lines
        back_lines = []
        for j in range(max(0, i-25), i):
            l = lines[j].strip()
            if l and not l.isdigit() and not l.startswith("Sec.") and not l.startswith("[Part") and not l.startswith("____"):
                back_lines.append(l)
        if back_lines:
            found_titles.append((i, " / ".join(back_lines)))
    i += 1

print(f"Found {len(found_titles)} Gazette page header title blocks in BNS:")
for pos, blk in found_titles[:15]:
    print(f"  Line {pos}: {blk[:120]}")

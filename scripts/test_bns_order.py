with open("data/cleaned/BNS_2023.txt", "r", encoding="utf-8") as f:
    text = f.read()

import re

# Find sections and inspect the text right before or around them
sec_positions = []
for m in re.finditer(r'(?:^|\n)\s*(\d+)\.\s*(?:\([0-9a-zA-Z]+\)|[A-Z])', text):
    sec_num = int(m.group(1))
    sec_positions.append((sec_num, m.start(), m.group(0)))

print(f"Total section matches in BNS: {len(sec_positions)}")
# Check sequential order
in_order = all(sec_positions[i][0] <= sec_positions[i+1][0] for i in range(len(sec_positions)-1))
print(f"Are section numbers monotonically increasing? {in_order}")
if not in_order:
    for i in range(len(sec_positions)-1):
        if sec_positions[i][0] > sec_positions[i+1][0]:
            print(f"  Out of order: {sec_positions[i][0]} at {sec_positions[i][1]} -> {sec_positions[i+1][0]} at {sec_positions[i+1][1]}")
            break

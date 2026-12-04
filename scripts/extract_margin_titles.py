with open("data/cleaned/BNS_2023.txt", "r", encoding="utf-8") as f:
    text = f.read()

import re

# Find all occurrences of margin titles right before page numbers / GAZETTE OF INDIA
margin_blocks = re.findall(r'([A-Za-z\s,\-–—()]{5,200}?)\n(?:\d+|Sec\.\s*1\])\s*\nTHE GAZETTE OF INDIA EXTRAORDINARY', text)
print(f"Margin blocks found: {len(margin_blocks)}")
all_titles = []
for mb in margin_blocks:
    # Each title is often separated by newline or period
    parts = re.split(r'\.\s*\n|\.\s*$', mb)
    for p in parts:
        clean = " ".join(p.split()).strip()
        if clean and len(clean) > 3 and not clean.startswith("THE GAZETTE"):
            all_titles.append(clean)

print(f"Total candidate titles extracted: {len(all_titles)}")
print("Sample titles:")
for t in all_titles[:20]:
    print(f"  - {t}")

# Look for 'Punishment for murder'
for t in all_titles:
    if "murder" in t.lower():
        print(f"  FOUND: {t}")

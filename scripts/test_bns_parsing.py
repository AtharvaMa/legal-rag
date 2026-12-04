import re

with open("data/cleaned/BNS_2023.txt", "r", encoding="utf-8") as f:
    bns_text = f.read()

print(f"BNS total length: {len(bns_text)}")

# Look for Section 103 in BNS
pos = bns_text.find("103.")
if pos != -1:
    print("\nBNS Section 103 area:")
    print(repr(bns_text[max(0, pos-200):pos+400]))

# Look for how sections are formatted in BNS:
matches = list(re.finditer(r'(?:^|\n)\s*(\d+)\.\s*(\([0-9a-zA-Z]+\)|[A-Z][^\n]+)', bns_text[:20000]))
print("\nFirst 15 section candidates in BNS:")
for m in matches[:15]:
    print(f"  Pos {m.start()}: {m.group(0).strip()[:80]}")

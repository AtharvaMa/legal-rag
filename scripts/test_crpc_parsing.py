import re

with open("data/cleaned/CrPC_1973.txt", "r", encoding="utf-8") as f:
    crpc_text = f.read()

print(f"CrPC total length: {len(crpc_text)}")

# Look for Section 41 in CrPC
pos = crpc_text.find("41. When police may arrest without warrant")
if pos != -1:
    print("\nCrPC Section 41 enactment area:")
    print(repr(crpc_text[max(0, pos-100):pos+400]))

# Check where Section 1 starts after TOC
s1_matches = [m.start() for m in re.finditer(r'1\.\s*Short title', crpc_text)]
print(f"\nCrPC '1. Short title' matches: {s1_matches}")
if len(s1_matches) > 1:
    print("Enactment starts at pos:", s1_matches[-1])
    print(repr(crpc_text[s1_matches[-1]-50:s1_matches[-1]+300]))

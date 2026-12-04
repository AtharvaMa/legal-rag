with open("data/cleaned/BNS_2023.txt", "r", encoding="utf-8") as f:
    text = f.read()

import re

# Look at the blocks between lines of underscores
blocks = re.findall(r'_{20,}\s*\n(.*?)\n\s*_{20,}', text, re.DOTALL)
print(f"Underline blocks in BNS: {len(blocks)}")
for b in blocks[:5]:
    lines = [l.strip() for l in b.strip().split('\n') if l.strip()]
    print("Block:", lines)

# Also check around Gazette headers
gazette_headers = list(re.finditer(r'THE GAZETTE OF INDIA EXTRAORDINARY', text))
print(f"Gazette headers in BNS: {len(gazette_headers)}")
for gh in gazette_headers[:5]:
    snippet = text[max(0, gh.start()-200):min(len(text), gh.end()+200)]
    print("--- Gazette Header Area ---")
    print(repr(snippet))

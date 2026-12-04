import re

# IPC 1860
with open("data/cleaned/IPC_1860.txt", "r", encoding="utf-8") as f:
    ipc_text = f.read()

s1_matches = [m.start() for m in re.finditer(r'1\.\s*Title and extent', ipc_text)]
ipc_enact = ipc_text[s1_matches[-1]:]

ipc_found = {}
pos = 0
for expected_sec in range(1, 512):
    # IPC sections are numbered 1, 2, ..., 511, some with A, B (e.g. 304A, 304B)
    # Search for number at start of line followed by title
    pattern = rf'(?:^|\n)\s*{expected_sec}\.\s*([^\n\u2014\.\-]+?)[\.\u2014\-]'
    m = re.search(pattern, ipc_enact[pos:])
    if m:
        ipc_found[expected_sec] = (pos + m.start(), m.group(1).strip())
        pos += m.start() + len(m.group(0))

print(f"IPC main sections found: {len(ipc_found)} / 511")

# CrPC 1973
with open("data/cleaned/CrPC_1973.txt", "r", encoding="utf-8") as f:
    crpc_text = f.read()

p_enact = crpc_text.find("CHAPTER I\nPRELIMINARY\n1. Short title")
crpc_enact = crpc_text[p_enact:]

crpc_found = {}
pos = 0
for expected_sec in range(1, 485):
    pattern = rf'(?:^|\n)\s*{expected_sec}\.\s*([^\n\u2014\.\-]+?)[\.\u2014\-]'
    m = re.search(pattern, crpc_enact[pos:])
    if m:
        crpc_found[expected_sec] = (pos + m.start(), m.group(1).strip())
        pos += m.start() + len(m.group(0))

print(f"CrPC main sections found: {len(crpc_found)} / 484")

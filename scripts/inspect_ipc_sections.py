import re

with open("data/cleaned/IPC_1860.txt", "r", encoding="utf-8") as f:
    ipc_text = f.read()

s1_matches = [m.start() for m in re.finditer(r'1\.\s*Title and extent', ipc_text)]
ipc_enact = ipc_text[s1_matches[-1]:]

# Let's inspect sections 300-305 in IPC
p300 = ipc_enact.find("300.")
print("Snippet around Section 300:")
print(repr(ipc_enact[p300:p300+600]))

p302 = ipc_enact.find("302.")
print("\nSnippet around Section 302:")
print(repr(ipc_enact[p302:p302+400]))

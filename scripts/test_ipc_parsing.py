import re

# Test section matching on reconstructed IPC text
with open("data/cleaned/IPC_1860.txt", "r", encoding="utf-8") as f:
    ipc_text = f.read()

# Look for ARRANGEMENT OF SECTIONS and where enactment begins
toc_idx = ipc_text.find("ARRANGEMENT OF SECTIONS")
print(f"IPC TOC index: {toc_idx}")

# In IPC, where does Section 1 of the enactment begin?
# In IPC TOC: "1.\nTitle and extent..."
# In IPC enactment: "CHAPTER I\nINTRODUCTION\n1. Title and extent of operation of the Code.—"
# Let's find matches for "1. Title and extent"
s1_matches = [m.start() for m in re.finditer(r'1\.\s*Title and extent', ipc_text)]
print(f"IPC '1. Title and extent' matches at indices: {s1_matches}")
if len(s1_matches) > 1:
    enact_start = s1_matches[-1]
    print(f"IPC Enactment starts at: {enact_start}")
    print("Snippet:")
    print(repr(ipc_text[max(0, enact_start-100):enact_start+300]))

# Check how sections are patterned in IPC enactment
enact_text = ipc_text[s1_matches[-1]:]
sec_pattern = re.compile(r'(?:^|\n)\s*(\d+[A-Z]?)\.\s*([^\n\u2014\.\-]+?)[\.\u2014\-]\s*(.*)', re.MULTILINE)
matches = list(re.finditer(r'(?:^|\n)\s*(\d+[A-Z]?)\.\s*([^\n\u2014\.\-]+?)[\.\u2014\-]', enact_text[:20000]))
print(f"\nIPC first section matches in enactment:")
for m in matches[:10]:
    print(f"  Sec {m.group(1)}: {m.group(2).strip()[:50]}")

# Let's test Section 302 in IPC
m302 = re.search(r'(?:^|\n)\s*302\.\s*([^\n\u2014\.\-]+?)[\.\u2014\-]\s*(.*)', enact_text)
if m302:
    print(f"\nIPC 302 Match:")
    print(f"  Sec: {m302.group(1)}, Title: {m302.group(2).strip()}")
    print(f"  Body: {m302.group(3)[:100]}")

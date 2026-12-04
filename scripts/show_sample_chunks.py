import json

with open('data/statute_chunks.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        c = json.loads(line)
        doc = c['metadata']['document_id']
        sec = str(c['metadata']['section_number'])
        if (doc == 'BNS_2023' and sec == '103') or \
           (doc == 'BNSS_2023' and sec == '35') or \
           (doc == 'IPC_1860' and sec == '302') or \
           (doc == 'CrPC_1973' and sec == '41'):
            cid = c["id"]
            print(f"=== {doc} Section {sec} (id: {cid}) ===")
            print("METADATA:", json.dumps(c['metadata'], indent=2))
            print("TEXT:")
            print(c['text'][:350])
            print("...\n" + "="*60 + "\n")

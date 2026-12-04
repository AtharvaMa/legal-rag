import json
from pathlib import Path
from qdrant_client import QdrantClient

# Configuration
DB_PATH = "data/qdrant_db"
COLLECTION_NAME = "legal_documents"
OUTPUT_FILE = "lexrag_sample.jsonl"
MAX_RECORDS = 500
BATCH_SIZE = 100

def main():
    client = QdrantClient(path=DB_PATH)

    try:
        info = client.get_collection(COLLECTION_NAME)
        print(f"Collection: {COLLECTION_NAME}")
        print(f"Total points: {info.points_count}")

        exported = 0
        offset = None

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            while exported < MAX_RECORDS:
                limit = min(BATCH_SIZE, MAX_RECORDS - exported)

                points, next_offset = client.scroll(
                    collection_name=COLLECTION_NAME,
                    limit=limit,
                    offset=offset,
                    with_payload=True,
                    with_vectors=False,
                )

                if not points:
                    break

                for point in points:
                    payload = point.payload or {}

                    # Support common payload formats
                    text = (
                        payload.get("text")
                        or payload.get("page_content")
                        or payload.get("content")
                        or ""
                    )

                    metadata = payload.get("metadata", {})
                    if not isinstance(metadata, dict):
                        metadata = {}

                    # Preserve other payload fields as metadata
                    for key, value in payload.items():
                        if key not in {
                            "text", "page_content", "content", "metadata"
                        }:
                            metadata.setdefault(key, value)

                    record = {
                        "id": str(point.id),
                        "text": text,
                        "metadata": metadata,
                    }

                    f.write(json.dumps(record, ensure_ascii=False) + "\n")
                    exported += 1

                print(f"Exported {exported} chunks")

                if next_offset is None:
                    break

                offset = next_offset

        print(f"\nDone. Exported {exported} records.")
        print(f"Output: {Path(OUTPUT_FILE).resolve()}")

    finally:
        client.close()

if __name__ == "__main__":
    main()
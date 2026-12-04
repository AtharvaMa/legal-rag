from pathlib import Path
import requests
import time
import json

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

def get_readable_id(chunk) -> str:
    payload = chunk.payload if hasattr(chunk, "payload") else {}
    doc_type = payload.get("document_type", "judgment")
    doc_id_val = payload.get("document_id", getattr(chunk, "id", "N/A"))
    sec_num = payload.get("section_number")
    if doc_type == "statute" and sec_num:
        return f"{doc_id_val} (Section {sec_num})"
    return str(doc_id_val)

def generate_legal_answer_stream(query: str, final_chunks: list):
    """Generator function that yields thinking/response chunks for streaming"""
    # 1. Format the chunks into a context block with up to 1500 chars
    context_block = ""
    for i, result in enumerate(final_chunks, 1):
        chunk = result["point"] if isinstance(result, dict) and "point" in result else result
        payload = chunk.payload

        # Extract base metadata
        case_name = payload.get('case_name', payload.get('act_name', 'N/A'))
        citation = payload.get('citation', 'N/A')
        text = payload.get('text', 'No text available.')

        # Up to 1500 characters per chunk
        text = text[:1500] + "..." if len(text) > 1500 else text

        court = payload.get('court', 'N/A')
        year = payload.get('year', 'N/A')
        page = payload.get('page', 'N/A')
        readable_id = get_readable_id(chunk)

        # Build compact source block
        context_block += f"--- SOURCE {i} ---\n"
        context_block += f"Case/Act: {case_name} | Court: {court} | Year: {year}\n"
        context_block += f"Citation: {citation} | Page: {page} | ID: {readable_id}\n"
        context_block += f"Text: {text}\n\n"

    # 2. Minimal system prompt
    system_prompt = """Indian legal assistant. Answer from sources only.
Format: ## Summary | ## Analysis | ## Laws | ## Cases | ## Sources"""

    # 3. Build prompt
    full_prompt = f"{system_prompt}\n\nQ: {query}\n\nSOURCES:\n{context_block}"

    # 4. Stream generation with num_ctx=8192, think=False, num_predict=3000
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen3:4b",
                "prompt": full_prompt,
                "stream": True,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 3000,
                    "num_ctx": 8192,
                    "top_k": 20,
                    "top_p": 0.85,
                    "repeat_penalty": 1.1,
                    "num_thread": 8
                }
            },
            timeout=600,
            stream=True
        )

        if response.status_code != 200:
            # Fallback if "think": False rejected by older Ollama versions
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "qwen3:4b",
                    "prompt": full_prompt,
                    "stream": True,
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 3000,
                        "num_ctx": 8192,
                        "top_k": 20,
                        "top_p": 0.85,
                        "repeat_penalty": 1.1,
                        "num_thread": 8
                    }
                },
                timeout=600,
                stream=True
            )

        if response.status_code != 200:
            yield json.dumps({"error": f"Ollama error: {response.status_code}"})
            return

        for line in response.iter_lines():
            if line:
                try:
                    data = json.loads(line.decode('utf-8'))

                    if 'thinking' in data and data['thinking']:
                        yield json.dumps({
                            "type": "thinking",
                            "content": data['thinking']
                        }) + "\n"

                    if 'response' in data and data['response']:
                        yield json.dumps({
                            "type": "response",
                            "content": data['response']
                        }) + "\n"

                    if data.get('done', False):
                        yield json.dumps({"type": "done"}) + "\n"
                        break
                except Exception:
                    continue

    except requests.exceptions.ConnectionError:
        yield json.dumps({"error": "Ollama not running"})
    except Exception as e:
        yield json.dumps({"error": str(e)})

def generate_legal_answer(query: str, final_chunks: list) -> str:
    # 1. Format the chunks with up to 1500 chars and readable IDs
    context_block = ""
    for i, result in enumerate(final_chunks, 1):
        chunk = result["point"] if isinstance(result, dict) and "point" in result else result
        payload = chunk.payload

        case_name = payload.get('case_name', payload.get('act_name', 'N/A'))
        citation = payload.get('citation', 'N/A')
        text = payload.get('text', 'No text available.')

        # Up to 1500 chars
        text = text[:1500] + "..." if len(text) > 1500 else text

        court = payload.get('court', 'N/A')
        year = payload.get('year', 'N/A')
        page = payload.get('page', 'N/A')
        readable_id = get_readable_id(chunk)

        # Build readable source block
        context_block += f"--- SOURCE {i} ---\n"
        context_block += f"Case/Act: {case_name}\n"
        context_block += f"Court: {court}\n"
        context_block += f"Year: {year}\n"
        context_block += f"Citation: {citation}\n"
        context_block += f"Page: {page}\n"
        context_block += f"Document ID: {readable_id}\n"
        context_block += f"Text: {text}\n\n"

    # 2. Optimized system prompt
    system_prompt = """You are an Indian legal assistant. Answer from provided sources only.

Format:
## Summary: [Plain language]
## Analysis: [Legal details]
## Laws: [Relevant sections]
## Cases: [If found, else state none]
## Sources: [Document IDs used]"""

    # 3. Build prompt
    full_prompt = f"{system_prompt}\n\nQUESTION: {query}\n\nSOURCES:\n{context_block}"

    prompt_chars = len(full_prompt)
    prompt_tokens_estimate = prompt_chars // 4
    print(f"Prompt size: ~{prompt_tokens_estimate} tokens ({prompt_chars} chars)")
    print("Sending to Qwen3:4b via Ollama (num_ctx=8192, think=False)...")

    llm_start = time.time()
    try:
        payload = {
            "model": "qwen3:4b",
            "prompt": full_prompt,
            "stream": True,
            "options": {
                "temperature": 0.1,
                "num_predict": 3000,
                "num_ctx": 8192,
                "top_k": 20,
                "top_p": 0.85,
                "repeat_penalty": 1.1,
                "num_thread": 8
            }
        }
        response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=600,
            stream=True
        )

        if response.status_code != 200:
            # Fallback if "think": False rejected by Ollama
            payload.pop("think", None)
            response = requests.post(
                "http://localhost:11434/api/generate",
                json=payload,
                timeout=600,
                stream=True
            )

        if response.status_code != 200:
            return f"Error: Ollama API returned status {response.status_code}"

        generated_text = ""
        thinking_text = ""
        print("[Generating", end="", flush=True)

        for line in response.iter_lines():
            if line:
                try:
                    data = json.loads(line.decode('utf-8'))

                    if 'thinking' in data and data['thinking']:
                        thinking_text += data['thinking']
                        print(".", end="", flush=True)

                    if 'response' in data and data['response']:
                        generated_text += data['response']
                        print(".", end="", flush=True)

                    if data.get('done', False):
                        break
                except Exception:
                    continue

        print("]")
        print(f"[Timing] Generation took: {time.time() - llm_start:.2f}s")

        final_text = generated_text if generated_text else thinking_text
        if not final_text:
            return "Error: Empty response from Ollama. The model may not be loaded."

        return final_text.strip()

    except requests.exceptions.ConnectionError:
        return "Error: Could not connect to Ollama. Make sure Ollama is running (ollama serve)."
    except requests.exceptions.Timeout:
        return "Error: Request timed out. Try reducing chunks or use a faster model."
    except Exception as e:
        return f"Error: {e}"

# ---------------------------------------------------------------------------
# INTERACTIVE CLI MODE
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    from retrieval_pipeline import LegalRetriever

    print("\n" + "=" * 70)
    print("LEGAL RAG SYSTEM - Interactive Mode")
    print("=" * 70)
    print("\nLoading embedding models and reranker...")
    print("Please wait...\n")

    retriever = LegalRetriever()

    print("\n" + "=" * 70)
    print("✓ Models loaded successfully!")
    print("=" * 70)
    print("\nYou can now ask legal questions.")
    print("Type 'exit', 'quit', or 'q' to exit.\n")

    try:
        while True:
            query = input("\n🔍 Ask a legal question: ").strip()

            if query.lower() in ["exit", "quit", "q"]:
                print("\nExiting... Thank you for using Legal RAG System!")
                break

            if not query:
                print("⚠️  Please enter a valid question.")
                continue

            print("\n1. Retrieving & Reranking...")
            top_chunks = retriever.retrieve_and_rerank(query, initial_k=30, final_k=5)

            if not top_chunks:
                print("⚠️  No relevant documents found for your query.")
                continue

            print("\n2. Generating Answer with Citations...")
            final_answer = generate_legal_answer(query, top_chunks)

            print("\n" + "=" * 70)
            print("ANSWER")
            print("=" * 70)
            print(final_answer)
            print("=" * 70)

    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Exiting...")

    finally:
        retriever.client.close()
        print("Connection closed. Goodbye!")

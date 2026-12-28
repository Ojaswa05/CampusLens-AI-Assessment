"""On-device question answering over one PDF, with page and passage citations.
Usage:  python rag.py ingest data/nep2020.pdf
        python rag.py ask "What is the target GER in higher education?"
        python rag.py chat
"""
import json, re, sys
from collections import Counter
from pathlib import Path
import numpy as np
import ollama
from pypdf import PdfReader

LLM = "llama3.2:3b"          # about 3.2B parameters, runs locally
EMBED = "nomic-embed-text"   # local embedding model
INDEX = Path("index")
CHUNK_WORDS, OVERLAP, TOP_K = 180, 40, 5
REFUSAL = "I could not find this in the document."

SYSTEM = f"""You answer questions using ONLY the passages given to you.
Rules:
1. After each claim, cite the passage ID in square brackets, for example [p12-c1].
2. If the passages do not contain the answer, reply exactly: {REFUSAL}
3. Never use outside knowledge. Keep the answer short."""


def chunk_pdf(path):
    reader = PdfReader(path)
    if len(reader.pages) < 40:
        sys.exit(f"Document has {len(reader.pages)} pages; at least 40 are required.")
    chunks = []
    for page_no, page in enumerate(reader.pages, 1):   # PDF page number, from 1
        words = (page.extract_text() or "").split()
        for n, start in enumerate(range(0, len(words), CHUNK_WORDS - OVERLAP), 1):
            chunks.append({"id": f"p{page_no}-c{n}", "page": page_no,
                           "text": " ".join(words[start:start + CHUNK_WORDS])})
            if start + CHUNK_WORDS >= len(words):
                break
    if not chunks:
        sys.exit("No text found. The PDF is probably scanned and needs OCR.")
    return chunks


def embed(texts, prefix):
    out = []
    for i in range(0, len(texts), 32):
        batch = [prefix + t for t in texts[i:i + 32]]
        out += ollama.embed(model=EMBED, input=batch)["embeddings"]
    v = np.array(out, dtype="float32")
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def ingest(path):
    chunks = chunk_pdf(path)
    vectors = embed([c["text"] for c in chunks], "search_document: ")
    INDEX.mkdir(exist_ok=True)
    np.save(INDEX / "vectors.npy", vectors)
    (INDEX / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
    print(f"Indexed {len(chunks)} passages.")


def bm25(question, texts, k1=1.5, b=0.75):
    """Keyword scores, to catch exact terms and numbers that embeddings can miss."""
    docs = [Counter(re.findall(r"\w+", t.lower())) for t in texts]
    avg = sum(sum(d.values()) for d in docs) / len(docs)
    scores = np.zeros(len(docs))
    for term in set(re.findall(r"\w+", question.lower())):
        df = sum(term in d for d in docs)
        idf = np.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
        for i, d in enumerate(docs):
            tf = d[term]
            scores[i] += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * sum(d.values()) / avg))
    return scores


def retrieve(question, mode="vector", k=TOP_K):
    if not (INDEX / "chunks.json").exists():
        sys.exit("No index yet. Run: python rag.py ingest <file.pdf>")
    chunks = json.loads((INDEX / "chunks.json").read_text(encoding="utf-8"))
    scores = np.load(INDEX / "vectors.npy") @ embed([question], "search_query: ")[0]
    if mode == "hybrid":   # reciprocal rank fusion of embedding and keyword rankings
        fused = np.zeros(len(chunks))
        for ranking in (scores, bm25(question, [c["text"] for c in chunks])):
            fused[np.argsort(-ranking)] += 1 / (60 + np.arange(len(chunks)))
        scores = fused
    return [dict(chunks[i], score=float(scores[i])) for i in np.argsort(-scores)[:k]]


def ask(question, mode="vector"):
    hits = retrieve(question, mode)
    context = "\n\n".join(f"[{h['id']}] (page {h['page']})\n{h['text']}" for h in hits)
    reply = ollama.chat(
        model=LLM,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": f"Passages:\n{context}\n\nQuestion: {question}"}],
        options={"temperature": 0, "num_ctx": 4096, "seed": 42},
    )["message"]["content"].strip()
    cited = set(re.findall(r"p\d+-c\d+", reply))
    used = [h for h in hits if h["id"] in cited]   # drops invented IDs
    return {"answer": reply, "sources": used, "retrieved": hits,
            "refused": REFUSAL.rstrip(".").lower() in reply.lower()}


def show(result):
    print("\n" + result["answer"])
    if result["refused"]:
        return
    if not result["sources"]:
        print("\nWarning: no valid citation in this answer. Check it by hand.")
    for s in result["sources"]:
        print(f"\nSource [{s['id']}], page {s['page']}:\n  \"{s['text'][:300]}...\"")


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "ingest":
        ingest(args[1])
    elif len(args) == 2 and args[0] == "ask":
        show(ask(args[1]))
    elif args == ["chat"]:
        while (q := input("\nQuestion (blank to quit): ").strip()):
            show(ask(q))
    else:
        print(__doc__)

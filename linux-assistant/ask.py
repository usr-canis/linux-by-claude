#!/usr/bin/env python3
"""Answer a Linux question from your offline docs, using a local Ollama model.

usage: ask.py "your question"

example: ask.py "how do I mount a USB drive"

Run build_index.py once first. Set ASK_MODEL to use a different chat model.
"""
import json, os, sys, urllib.error, urllib.request
import numpy as np

HOME = os.path.expanduser("~/linux-assistant")
OLLAMA = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = os.environ.get("ASK_MODEL", "qwen3.5:4b")
TOP_K = 4

SYSTEM = ("You are a concise Linux helper. Answer using the documentation excerpts given. "
          "Put commands in code blocks. If the excerpts do not cover the question, say so "
          "and give your best guess clearly marked as a guess.")

def post(path, payload):
    req = urllib.request.Request(OLLAMA + path, json.dumps(payload).encode(),
                                 {"Content-Type": "application/json"})
    try:
        return urllib.request.urlopen(req)
    except urllib.error.HTTPError as e:   # e.g. 404: the model isn't downloaded
        sys.exit(f"Ollama refused the request: {e.read().decode(errors='replace').strip()}\n"
                 f"If the model is missing, run: ollama pull {payload['model']}")
    except urllib.error.URLError as e:
        sys.exit(f"Can't reach Ollama at {OLLAMA} ({e.reason}). Start it with: ollama serve")

def main():
    q = " ".join(sys.argv[1:]).strip()
    if q in ("-h", "--help"):
        print(__doc__.strip())
        return
    if not q:
        sys.exit('usage: ask.py "your question"')
    try:
        with open(f"{HOME}/index/chunks.json", encoding="utf-8") as f:
            chunks = json.load(f)
        vecs = np.load(f"{HOME}/index/vectors.npy")
    except FileNotFoundError:
        sys.exit(f"No index in {HOME}/index yet. Run build_index.py first.")
    qv = np.array(json.load(post("/api/embed", {"model": EMBED_MODEL,
                  "input": ["search_query: " + q]}))["embeddings"][0], dtype=np.float32)
    best = np.argsort(vecs @ (qv / np.linalg.norm(qv)))[::-1][:TOP_K]
    context = "\n\n---\n\n".join(chunks[i]["text"] for i in best)
    msgs = [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Documentation:\n{context}\n\nQuestion: {q}"}]
    with post("/api/chat", {"model": CHAT_MODEL, "messages": msgs, "stream": True,
                            "think": False, "keep_alive": "30m",
                            "options": {"temperature": 0.2, "num_ctx": 4096}}) as r:
        for line in r:
            part = json.loads(line)
            if "error" in part:
                sys.exit(f"\nOllama stopped early: {part['error']}")
            print(part.get("message", {}).get("content", ""), end="", flush=True)
    print("\n\nSources: " + ", ".join(dict.fromkeys(chunks[i]["source"] for i in best)))

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)

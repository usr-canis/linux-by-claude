#!/usr/bin/env python3
"""ask "how do I mount a USB drive" -> answer from your offline docs."""
import json, os, sys, urllib.request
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
    return urllib.request.urlopen(req)

def main():
    q = " ".join(sys.argv[1:]).strip()
    if not q:
        sys.exit('usage: ask "your question"')
    chunks = json.load(open(f"{HOME}/index/chunks.json"))
    vecs = np.load(f"{HOME}/index/vectors.npy")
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
            print(json.loads(line).get("message", {}).get("content", ""), end="", flush=True)
    print("\n\nSources: " + ", ".join(dict.fromkeys(chunks[i]["source"] for i in best)))

if __name__ == "__main__":
    main()

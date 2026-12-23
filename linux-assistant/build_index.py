#!/usr/bin/env python3
"""Turn offline Linux docs into a searchable index (chunks.json + vectors.npy).

usage: build_index.py [tldr] [man] [archwiki] [notes]

With no names, every source is indexed. Each run replaces the previous index.
Docs are read from ~/linux-assistant/docs, and man pages from /usr/share/man.

example: build_index.py man notes
"""
import glob, html.parser, json, os, re, subprocess, sys, urllib.error, urllib.request
import numpy as np

HOME = os.path.expanduser("~/linux-assistant")
OLLAMA = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
CHUNK_CHARS = 800

def embed(texts):
    body = json.dumps({"model": EMBED_MODEL, "input": texts}).encode()
    req = urllib.request.Request(f"{OLLAMA}/api/embed", body, {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r)["embeddings"]
    except urllib.error.HTTPError as e:   # e.g. 404: the model isn't downloaded
        sys.exit(f"\nOllama refused the request: {e.read().decode(errors='replace').strip()}\n"
                 f"If the model is missing, run: ollama pull {EMBED_MODEL}")
    except urllib.error.URLError as e:
        sys.exit(f"\nCan't reach Ollama at {OLLAMA} ({e.reason}). Start it with: ollama serve")

def chunk(title, text):
    # split on blank lines, then pack paragraphs into ~CHUNK_CHARS pieces
    parts, cur = [], ""
    for para in re.split(r"\n\s*\n", text):
        para = re.sub(r"[ \t]+", " ", para).strip()
        if not para:
            continue
        if cur and len(cur) + len(para) > CHUNK_CHARS:
            parts.append(cur)
            cur = ""
        cur = (cur + "\n\n" + para).strip()
        while len(cur) > CHUNK_CHARS * 1.5:   # very long paragraph
            parts.append(cur[:CHUNK_CHARS])
            cur = cur[CHUNK_CHARS:]
    if cur:
        parts.append(cur)
    return [{"source": title, "text": f"[{title}]\n{p}"} for p in parts]

def tldr_docs():
    for f in glob.glob(f"{HOME}/docs/tldr/pages/linux/*.md") + glob.glob(f"{HOME}/docs/tldr/pages/common/*.md"):
        yield "tldr " + os.path.basename(f)[:-3], open(f, encoding="utf-8").read()

def man_docs():
    env = dict(os.environ, MANWIDTH="100", MAN_KEEP_FORMATTING="0")
    for sec in ("1", "5", "8"):
        for f in sorted(glob.glob(f"/usr/share/man/man{sec}/*")):
            name = re.sub(r"\.(gz|bz2|xz|zst)$", "", os.path.basename(f)).rsplit(".", 1)[0]
            try:
                out = subprocess.run(["man", "-P", "cat", sec, name], env=env,
                                     capture_output=True, text=True, timeout=20).stdout
            except subprocess.TimeoutExpired:
                continue
            except FileNotFoundError:
                sys.exit("The man command isn't installed. Install man-db, or leave out the man source.")
            out = re.sub(r".\x08", "", out)          # strip bold/underline overstrike
            if out.strip():
                yield f"man {name}({sec})", out

class _Strip(html.parser.HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer"}
    def __init__(self):
        super().__init__(); self.out = []; self.skip = 0
    def handle_starttag(self, tag, a):
        if tag in self.SKIP: self.skip += 1
        if tag in ("p", "pre", "li", "h1", "h2", "h3", "h4", "tr", "div"): self.out.append("\n\n")
    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip: self.skip -= 1
    def handle_data(self, d):
        if not self.skip: self.out.append(d)

def archwiki_docs():
    for f in glob.glob(f"{HOME}/docs/arch-wiki/html/en/*.html"):
        p = _Strip(); p.feed(open(f, encoding="utf-8", errors="ignore").read())
        title = "ArchWiki " + os.path.basename(f)[:-5].replace("_", " ")
        yield title, "".join(p.out)

def notes_docs():
    for f in glob.glob(f"{HOME}/docs/notes/*.md") + glob.glob(f"{HOME}/docs/notes/*.txt"):
        yield "note " + os.path.basename(f), open(f, encoding="utf-8").read()

SOURCES = {"tldr": tldr_docs, "man": man_docs, "archwiki": archwiki_docs, "notes": notes_docs}

def main():
    wanted = sys.argv[1:] or list(SOURCES)
    if "-h" in wanted or "--help" in wanted:
        print(__doc__.strip())
        return
    unknown = [name for name in wanted if name not in SOURCES]
    if unknown:
        sys.exit(f"Unknown source: {', '.join(unknown)}. Choose from: {', '.join(SOURCES)}.")
    chunks = []
    for name in wanted:
        n = 0
        for title, text in SOURCES[name]():
            chunks += chunk(title, text); n += 1
        print(f"{name}: {n} pages")
    if not chunks:
        sys.exit(f"Nothing to index. Put docs in {HOME}/docs (see the README). The old index is unchanged.")
    print(f"{len(chunks)} chunks, embedding (this is the slow part)...")
    vecs = []
    for i in range(0, len(chunks), 32):
        vecs += embed(["search_document: " + c["text"] for c in chunks[i:i + 32]])
        print(f"\r{min(i + 32, len(chunks))}/{len(chunks)}", end="", flush=True)
    v = np.array(vecs, dtype=np.float32)
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    os.makedirs(f"{HOME}/index", exist_ok=True)
    np.save(f"{HOME}/index/vectors.npy", v)
    with open(f"{HOME}/index/chunks.json", "w", encoding="utf-8") as f:
        json.dump(chunks, f)
    print("\nindex saved to", f"{HOME}/index")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)

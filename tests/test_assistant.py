"""Run the assistant's two commands against a stand-in for Ollama."""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from importlib.util import find_spec
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / "linux-assistant"


class FakeOllama(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/embed":
            reply = {"embeddings": [[float("mount" in t), float("network" in t), 0.1] for t in body["input"]]}
            lines = [reply]
        else:
            excerpts = body["messages"][1]["content"]
            first = excerpts.split("[")[1].split("]")[0]
            lines = [{"message": {"content": "Best match: "}}, {"message": {"content": first}}]
        self.send_response(200)
        self.end_headers()
        self.wfile.write("\n".join(map(json.dumps, lines)).encode())

    def log_message(self, *args):
        pass


@unittest.skipUnless(find_spec("numpy"), "NumPy is not installed")
class AssistantTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)

    def run_tool(self, tool, *args, port=9):
        # Same script, pointed at the stand-in server's port.
        code = (TOOLS / tool).read_text().replace("localhost:11434", f"127.0.0.1:{port}")
        return subprocess.run([sys.executable, "-c", code, *args], capture_output=True, text=True,
                              env={**os.environ, "HOME": str(self.home), "no_proxy": "*"}, timeout=60)

    def add_notes(self):
        notes = self.home / "linux-assistant/docs/notes"
        notes.mkdir(parents=True)
        (notes / "disks.md").write_text("Use mount to attach a disk.")
        (notes / "net.md").write_text("Use ip to inspect the network.")

    def test_index_then_ask(self):
        self.add_notes()
        server = HTTPServer(("127.0.0.1", 0), FakeOllama)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        port = server.server_port
        built = self.run_tool("build_index.py", "notes", port=port)
        self.assertEqual(built.returncode, 0, built.stderr)
        asked = self.run_tool("ask.py", "how do I mount a disk", port=port)
        self.assertEqual(asked.returncode, 0, asked.stderr)
        self.assertIn("Best match: note disks.md", asked.stdout)
        self.assertIn("Sources: note disks.md", asked.stdout)

    def assertFails(self, result, message):
        self.assertEqual(result.returncode, 1)
        self.assertIn(message, result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_problems_are_explained(self):
        self.assertFails(self.run_tool("ask.py", "anything"), "Run build_index.py first")
        self.assertFails(self.run_tool("build_index.py", "nmae"), "Unknown source: nmae")
        self.assertFails(self.run_tool("build_index.py", "notes"), "Nothing to index")
        self.add_notes()
        self.assertFails(self.run_tool("build_index.py", "notes"), "ollama serve")
        self.assertEqual(self.run_tool("build_index.py", "--help").returncode, 0)


if __name__ == "__main__":
    unittest.main()

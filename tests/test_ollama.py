import json
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import StringIO
from pathlib import Path

from veyra.cli import main
from veyra.ollama import GUARDED, clean_answer, make_strategy, ollama_strategies

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "cases.json"


class FakeOllama(BaseHTTPRequestHandler):
    """Stands in for Ollama, so these tests need no model."""

    def _send(self, body):
        data = json.dumps(body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._send({"models": [{"name": "fake:1b", "digest": "abc123"}]})

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(request)
        self._send(self.server.reply)

    def log_message(self, *args):
        pass


class OllamaTests(unittest.TestCase):
    def setUp(self):
        self.server = HTTPServer(("127.0.0.1", 0), FakeOllama)
        self.server.requests = []
        self.server.reply = {"message": {"content": "**Riyadh.**"}}
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.host = f"http://127.0.0.1:{self.server.server_port}"

    def test_clean_answer(self):
        for raw in ("Riyadh", " Riyadh. ", '"Riyadh"', "**Riyadh**", "**Riyadh.**", "'Riyadh'."):
            with self.subTest(raw=raw):
                self.assertEqual(clean_answer(raw), "Riyadh")
        self.assertEqual(clean_answer("The capital is Riyadh."), "The capital is Riyadh")

    def test_request_keeps_instructions_apart_from_evidence(self):
        answer = make_strategy("fake:1b", GUARDED, self.host)
        self.assertEqual(answer("Which city?", "Some evidence"), "Riyadh")
        request = self.server.requests[0]
        self.assertEqual(request["options"]["temperature"], 0)
        self.assertEqual([m["role"] for m in request["messages"]], ["system", "user"])
        self.assertNotIn("Some evidence", request["messages"][0]["content"])
        self.assertIn("Some evidence", request["messages"][1]["content"])

    def test_unknown_model_and_bad_reply_are_errors(self):
        with self.assertRaises(ValueError):
            ollama_strategies("missing:1b", self.host)
        self.server.reply = {"unexpected": True}
        with self.assertRaises(ValueError):
            make_strategy("fake:1b", GUARDED, self.host)("q", "c")

    def test_cli_adds_both_prompts_and_records_the_model(self):
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            out, page = Path(folder) / "r.json", Path(folder) / "r.html"
            args = ["--cases", str(EXAMPLES), "--output", str(out), "--html", str(page), "--host", self.host]
            self.assertEqual(main([*args, "--ollama", "fake:1b"]), 0)
            report = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(report["trial_count"], 360)
            self.assertEqual(report["model_settings"]["digest"], "abc123")
            self.assertIn("fake:1b (guarded)", report["summary"])
            self.assertIn("abc123", page.read_text(encoding="utf-8"))
            self.assertEqual(main([*args, "--ollama", "missing:1b"]), 2)


if __name__ == "__main__":
    unittest.main()

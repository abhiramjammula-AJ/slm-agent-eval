import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from slmeval.models import OllamaModel


class FakeOllama(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FakeOllama.last = body
        out = json.dumps({"message": {"role": "assistant", "content": "ok"}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *args):
        pass


def test_ollama_model_calls_chat_api_and_names_files_safely():
    server = HTTPServer(("127.0.0.1", 0), FakeOllama)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        m = OllamaModel("qwen2.5-coder:0.5b", host=f"http://127.0.0.1:{server.server_port}")
        assert m.generate([{"role": "user", "content": "hi"}]) == "ok"
        assert FakeOllama.last["model"] == "qwen2.5-coder:0.5b"
        assert FakeOllama.last["options"]["temperature"] == 0
        assert ":" not in m.name
    finally:
        server.shutdown()

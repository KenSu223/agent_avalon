#!/usr/bin/env python3
"""Local CPU embedding server (rebuilt 2026-12-06; the original ran on the retired host and was not in the repo).

OpenAI-compatible POST /v1/embeddings on 127.0.0.1:8002 serving BAAI/bge-small-en-v1.5 (384 dims) through
sentence-transformers on CPU, L2-normalised (the bge convention; frameworks.RawRAG ranks by dot product).
Accepts {"model", "input": str | [str], "encoding_format": "float" | "base64"}; any model name maps to bge-small.
Used by framework_study/src/frameworks.py (RawRAG, Mem0, Nemori) as EMBED = http://127.0.0.1:8002/v1.
Run with the embedding environment: /home/ubuntu/llm_infra/embed-env/bin/python infra/embed_server.py
"""
import base64, json, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_ID = "BAAI/bge-small-en-v1.5"
model = SentenceTransformer(MODEL_ID, device="cpu")
lock = threading.Lock()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        if self.path.startswith("/v1/models"):
            return self.send(200, {"data": [{"id": "bge-small", "model": MODEL_ID, "dims": 384}]})
        self.send(404, {"error": "not found"})

    def do_POST(self):
        if not self.path.startswith("/v1/embeddings"):
            return self.send(404, {"error": "not found"})
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            inp = req.get("input", [])
            texts = [inp] if isinstance(inp, str) else list(inp)
            if texts and not isinstance(texts[0], str):
                return self.send(400, {"error": "token-id input is not supported"})
            with lock:
                vecs = model.encode(texts, batch_size=64, normalize_embeddings=True, convert_to_numpy=True).astype(np.float32)
            b64 = req.get("encoding_format") == "base64"
            data = [{"object": "embedding", "index": i, "embedding": base64.b64encode(v.tobytes()).decode() if b64 else v.tolist()}
                    for i, v in enumerate(vecs)]
            n = sum(len(t.split()) for t in texts)
            return self.send(200, {"object": "list", "data": data, "model": "bge-small", "usage": {"prompt_tokens": n, "total_tokens": n}})
        except Exception as e:
            return self.send(500, {"error": repr(e)[:500]})


if __name__ == "__main__":
    print(f"embedding server: {MODEL_ID} on 127.0.0.1:8002", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8002), H).serve_forever()

"""Tiny web server for the house cost calculator.

Serves the static page from ./app and a small JSON API for saved houses:
  GET    /api/houses          -> list of saved houses
  POST   /api/houses          -> save {"name": ..., "inputs": {...}} (same name overwrites)
  DELETE /api/houses/<name>   -> delete a saved house
  POST   /api/benchmark       -> {"name": ...} marks one house as the benchmark ({"name": null} clears it)
Houses are stored in $DATA_DIR/houses.json (default /data).
"""
import json
import os
import tempfile
import threading
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(ROOT, "app")
DATA_DIR = os.environ.get("DATA_DIR", "/data")
DATA_FILE = os.path.join(DATA_DIR, "houses.json")
PORT = int(os.environ.get("PORT", "8000"))
INPUT_KEYS = ("price", "down", "rate", "amort", "fee", "other")
MAX_NAME = 80

lock = threading.Lock()


def load_houses():
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return data.get("houses", []) if isinstance(data, dict) else []
    except FileNotFoundError:
        return []


def save_houses(houses):
    os.makedirs(DATA_DIR, exist_ok=True)
    # Write to a temp file and rename, so a crash never leaves a half-written file.
    fd, tmp = tempfile.mkstemp(dir=DATA_DIR, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump({"houses": houses}, f, ensure_ascii=False, indent=2)
    os.chmod(tmp, 0o644)
    os.replace(tmp, DATA_FILE)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def api_name(self):
        """Return the house name for /api/houses/<name>, "" for /api/houses, None otherwise."""
        path = urlparse(self.path).path.rstrip("/")
        if path == "/api/houses":
            return ""
        if path.startswith("/api/houses/"):
            return unquote(path[len("/api/houses/"):])
        return None

    def do_GET(self):
        if self.api_name() == "":
            with lock:
                return self.send_json(200, load_houses())
        if self.api_name() is not None:
            return self.send_json(404, {"error": "not found"})
        return super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path.rstrip("/") == "/api/benchmark":
            return self.set_benchmark()
        if self.api_name() != "":
            return self.send_json(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > 10_000:
                raise ValueError("request too large")
            data = json.loads(self.rfile.read(length) or b"{}")
            name = str(data.get("name", "")).strip()
            if not name or len(name) > MAX_NAME:
                raise ValueError(f"name must be 1-{MAX_NAME} characters")
            raw = data.get("inputs") or {}
            inputs = {k: float(raw.get(k, 0) or 0) for k in INPUT_KEYS}
        except (ValueError, TypeError, AttributeError) as e:
            return self.send_json(400, {"error": str(e)})
        house = {"name": name, "inputs": inputs,
                 "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        with lock:
            houses = load_houses()
            old = next((h for h in houses if h.get("name") == name), None)
            if old and old.get("benchmark"):
                house["benchmark"] = True  # replacing a house keeps its benchmark status
            houses = [h for h in houses if h.get("name") != name]
            houses.append(house)
            save_houses(houses)
        return self.send_json(200, house)

    def set_benchmark(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(min(length, 10_000)) or b"{}")
            name = data.get("name")
        except (ValueError, TypeError, AttributeError) as e:
            return self.send_json(400, {"error": str(e)})
        with lock:
            houses = load_houses()
            if name is not None and not any(h.get("name") == name for h in houses):
                return self.send_json(404, {"error": "no such house"})
            for h in houses:
                if h.get("name") == name:
                    h["benchmark"] = True
                else:
                    h.pop("benchmark", None)
            save_houses(houses)
        return self.send_json(200, {"benchmark": name})

    def do_DELETE(self):
        name = self.api_name()
        if not name:
            return self.send_json(404, {"error": "not found"})
        with lock:
            houses = load_houses()
            kept = [h for h in houses if h.get("name") != name]
            if len(kept) == len(houses):
                return self.send_json(404, {"error": "no such house"})
            save_houses(kept)
        return self.send_json(200, {"deleted": name})


if __name__ == "__main__":
    print(f"Serving on port {PORT}, saving houses to {DATA_FILE}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()

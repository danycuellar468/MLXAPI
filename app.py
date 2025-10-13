import json
from pathlib import Path
from flask import Flask, jsonify
from flask_cors import CORS
import os

# ---------- Config ----------
VERSION = os.getenv("API_VERSION", "2025-10-13-a")
WEIGHTS_PATH = Path("weights.json")

# ---------- App ----------
app = Flask(__name__)
CORS(app)  # abre CORS; luego puedes restringir orígenes

def load_weights():
    if not WEIGHTS_PATH.exists():
        raise FileNotFoundError(f"Missing {WEIGHTS_PATH.resolve()}")
    with open(WEIGHTS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    # Validaciones mínimas
    shape = data.get("shape", {})
    D, K = shape.get("D"), shape.get("K")
    W, b = data.get("W"), data.get("b")
    assert K == 4, "K must be 4 (four diseases)"
    assert isinstance(W, list) and len(W) == D * K, "W shape mismatch"
    assert isinstance(b, list) and len(b) == K, "b shape mismatch"
    return data

@app.get("/health")
def health():
    return jsonify({"status": "ok", "version": VERSION})

@app.get("/weights/current")
def current_weights():
    payload = load_weights()
    # Forzar versión de API si quieres sobrescribir
    payload["version"] = payload.get("version", VERSION)
    return jsonify(payload)

if __name__ == "__main__":
    # Ejecuta: python app.py
    app.run(host="0.0.0.0", port=8000, debug=True)

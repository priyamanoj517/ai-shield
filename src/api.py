
"""FastAPI backend for AI Shield Phase 2.
Run: .venv/bin/uvicorn api:app --app-dir src --port 8000
"""
import json
from pathlib import Path
from fastapi import FastAPI
from pydantic import BaseModel
from shield import process_request, AUDIT_PATH

app = FastAPI(title="AI Shield", version="0.2.0")

class ChatRequest(BaseModel):
    message: str
    claimed_role: str = "student"
    verified_role: str = "student"

@app.get("/health")
def health():
    return {"status": "ok", "service": "AI Shield", "phase": 2}

@app.post("/chat")
def chat(req: ChatRequest):
    return process_request(req.message, claimed_role=req.claimed_role,
                           verified_role=req.verified_role, source="api")

@app.get("/audit")
def audit(limit: int = 20):
    if not AUDIT_PATH.exists():
        return {"entries": []}
    lines = AUDIT_PATH.read_text(encoding="utf-8").strip().splitlines()
    return {"entries": [json.loads(x) for x in lines[-limit:]]}

from pathlib import Path as _Path
from fastapi.responses import FileResponse

_DASHBOARD = _Path(__file__).resolve().parents[1] / "dashboard" / "index.html"

@app.get("/")
def dashboard():
    return FileResponse(_DASHBOARD)

@app.get("/metrics")
def metrics():
    root = _Path(__file__).resolve().parents[1] / "reports"
    out = {}
    for name in ("metrics.json", "phase2_metrics.json"):
        p = root / name
        out[name] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    return out

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import ast
import os

app = FastAPI()

# =========================
# FRONTEND STATIC FILES
# =========================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app.mount("/frontend", StaticFiles(directory=FRONTEND_DIR), name="frontend")


# =========================
# REQUEST MODEL
# =========================
class Req(BaseModel):
    code: str
    user_id: str = "web"


# =========================
# ROOT
# =========================
@app.get("/")
def home():
    return FileResponse(os.path.join(FRONTEND_DIR, "ide.html"))


@app.get("/health")
def health():
    return {"status": "ok"}


# =========================
# IDE PAGE
# =========================
@app.get("/ide")
def ide():
    return FileResponse(os.path.join(FRONTEND_DIR, "ide.html"))


# =========================
# ANALYZE
# =========================
@app.post("/analyze")
def analyze(req: Req):

    try:
        tree = ast.parse(req.code)
        funcs = len([n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)])
        classes = len([n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)])
    except Exception:
        return {"ai": "❌ Syntax error"}

    score = 100 - (10 if funcs == 0 else 0) - (10 if classes == 0 else 0)

    return {
        "ai": f"""🧠 ANALYSIS

Functions: {funcs}
Classes: {classes}
Score: {score}/100"""
    }


# =========================
# FIX
# =========================
@app.post("/fix")
def fix(req: Req):
    return {
        "ai": f"""🔧 FIXED VERSION:

{req.code}

# (AI fix placeholder)"""
    }


# =========================
# RUN (SAFE)
# =========================
@app.post("/run")
def run(req: Req):
    return {"output": "⚡ Execution simulated (safe mode)"}

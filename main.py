# app/main.py
from fastapi import FastAPI
from app.db import init_db
from app.config import GEMINI_MODEL_DEFAULT, DB_PATH

from app.routes.ceo import router as ceo_router
from app.routes.approvals import router as approvals_router
from app.routes.audit import router as audit_router
from app.routes.plans import router as plans_router

init_db()

app = FastAPI(title="Agentic Enterprise (Insurance) - Grounded + Governed")

app.include_router(ceo_router)
app.include_router(approvals_router)
app.include_router(audit_router)
app.include_router(plans_router)

@app.get("/health")
def health():
    return {"status": "ok", "default_model": GEMINI_MODEL_DEFAULT}

@app.get("/db-info")
def db_info():
    return {"db_path": DB_PATH}

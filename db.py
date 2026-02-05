# app/db.py
import json
import sqlite3
import datetime
import uuid
from typing import Any, Dict, List, Optional

from app.config import DB_PATH


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
      CREATE TABLE IF NOT EXISTS audit (
        id TEXT PRIMARY KEY,
        ts TEXT,
        event_type TEXT,
        payload TEXT
      )
    """)

    cur.execute("""
      CREATE TABLE IF NOT EXISTS approvals (
        id TEXT PRIMARY KEY,
        ts TEXT,
        status TEXT,
        approver_role TEXT,
        reason TEXT,
        related_plan_id TEXT,
        payload TEXT
      )
    """)

    cur.execute("""
      CREATE TABLE IF NOT EXISTS plans (
        id TEXT PRIMARY KEY,
        ts TEXT,
        status TEXT,
        payload TEXT
      )
    """)

    conn.commit()
    conn.close()


def _conn():
    return sqlite3.connect(DB_PATH)


# ---------------- Audit ----------------
def log_event(event_type: str, payload: Dict[str, Any]) -> str:
    audit_id = str(uuid.uuid4())
    conn = _conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO audit (id, ts, event_type, payload) VALUES (?, ?, ?, ?)",
        (audit_id, datetime.datetime.utcnow().isoformat(), event_type, json.dumps(payload, ensure_ascii=False))
    )
    conn.commit()
    conn.close()
    return audit_id


def list_audit(limit: int = 50) -> List[Dict[str, Any]]:
    conn = _conn()
    cur = conn.cursor()
    cur.execute("SELECT id, ts, event_type, payload FROM audit ORDER BY ts DESC LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "ts": r[1], "event_type": r[2], "payload": json.loads(r[3])} for r in rows]


def get_audit(audit_id: str) -> Optional[Dict[str, Any]]:
    conn = _conn()
    cur = conn.cursor()
    cur.execute("SELECT id, ts, event_type, payload FROM audit WHERE id=?", (audit_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return {"id": row[0], "ts": row[1], "event_type": row[2], "payload": json.loads(row[3])}


# ---------------- Plans ----------------
def create_plan(payload: Dict[str, Any], status: str) -> str:
    plan_id = str(uuid.uuid4())
    conn = _conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO plans (id, ts, status, payload) VALUES (?, ?, ?, ?)",
        (plan_id, datetime.datetime.utcnow().isoformat(), status, json.dumps(payload, ensure_ascii=False))
    )
    conn.commit()
    conn.close()
    return plan_id


def get_plan(plan_id: str) -> Optional[Dict[str, Any]]:
    conn = _conn()
    cur = conn.cursor()
    cur.execute("SELECT id, ts, status, payload FROM plans WHERE id=?", (plan_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return {"id": row[0], "ts": row[1], "status": row[2], "payload": json.loads(row[3])}


def update_plan_status(plan_id: str, status: str):
    conn = _conn()
    cur = conn.cursor()
    cur.execute("UPDATE plans SET status=? WHERE id=?", (status, plan_id))
    conn.commit()
    conn.close()


def update_plan_payload(plan_id: str, payload: Dict[str, Any]):
    conn = _conn()
    cur = conn.cursor()
    cur.execute("UPDATE plans SET payload=? WHERE id=?", (json.dumps(payload, ensure_ascii=False), plan_id))
    conn.commit()
    conn.close()


# ---------------- Approvals ----------------
def create_approval(approver_role: str, reason: str, related_plan_id: str, payload: Dict[str, Any]) -> str:
    approval_id = str(uuid.uuid4())
    conn = _conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO approvals (id, ts, status, approver_role, reason, related_plan_id, payload) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (approval_id, datetime.datetime.utcnow().isoformat(), "PENDING", approver_role, reason, related_plan_id,
         json.dumps(payload, ensure_ascii=False))
    )
    conn.commit()
    conn.close()
    return approval_id


def list_approvals(status: str = "PENDING") -> List[Dict[str, Any]]:
    conn = _conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, ts, status, approver_role, reason, related_plan_id, payload
        FROM approvals WHERE status=? ORDER BY ts DESC
    """, (status,))
    rows = cur.fetchall()
    conn.close()
    return [{
        "id": r[0], "ts": r[1], "status": r[2], "approver_role": r[3],
        "reason": r[4], "related_plan_id": r[5], "payload": json.loads(r[6])
    } for r in rows]


def approvals_for_plan(plan_id: str) -> List[Dict[str, Any]]:
    conn = _conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, ts, status, approver_role, reason, related_plan_id, payload
        FROM approvals WHERE related_plan_id=? ORDER BY ts DESC
    """, (plan_id,))
    rows = cur.fetchall()
    conn.close()
    return [{
        "id": r[0], "ts": r[1], "status": r[2], "approver_role": r[3],
        "reason": r[4], "related_plan_id": r[5], "payload": json.loads(r[6])
    } for r in rows]


def set_approval_status(approval_id: str, status: str):
    conn = _conn()
    cur = conn.cursor()
    cur.execute("UPDATE approvals SET status=? WHERE id=?", (status, approval_id))
    conn.commit()
    conn.close()

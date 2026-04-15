import json
import os
import threading
from datetime import datetime
from typing import Any, Dict
from urllib import error, request

from fastapi import FastAPI, Header, HTTPException


app = FastAPI(title="SmartPOS Cloud Sync Receiver", version="2.0.0")

API_KEY = str(os.getenv("SMARTPOS_SERVER_API_KEY", "")).strip()
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(DATA_DIR, "received_sync.jsonl")
SUPABASE_URL = str(os.getenv("SUPABASE_URL", "")).strip().rstrip("/")
SUPABASE_SERVICE_ROLE_KEY = str(os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")).strip()
SUPABASE_TABLE = str(os.getenv("SUPABASE_TABLE", "smartpos_sync_events")).strip() or "smartpos_sync_events"
FAIL_ON_SUPABASE_ERROR = str(os.getenv("FAIL_ON_SUPABASE_ERROR", "1")).strip().lower() in {
    "1", "true", "yes", "on"
}

EVENT_LOCK = threading.Lock()


def _authorize(auth_header: str) -> None:
    if not API_KEY:
        return
    expected = f"Bearer {API_KEY}"
    if auth_header != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")


def _safe_json_line_to_dict(raw_line):
    try:
        data = json.loads(raw_line)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _load_seen_event_ids() -> set[str]:
    event_ids = set()
    if not os.path.exists(DATA_FILE):
        return event_ids

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as fp:
            for line in fp:
                parsed = _safe_json_line_to_dict(line)
                event_id = str(parsed.get("sync_event_id") or "").strip()
                if event_id:
                    event_ids.add(event_id)
    except OSError:
        pass

    return event_ids


SEEN_EVENT_IDS = _load_seen_event_ids()


def _append_jsonl(record: Dict[str, Any]) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(DATA_FILE, "a", encoding="utf-8") as fp:
        fp.write(json.dumps(record, ensure_ascii=False) + "\n")


def _supabase_is_configured() -> bool:
    return bool(SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY and SUPABASE_TABLE)


def _write_supabase(record: Dict[str, Any]) -> tuple[bool, str]:
    if not _supabase_is_configured():
        return False, "Supabase not configured."

    endpoint = f"{SUPABASE_URL}/rest/v1/{SUPABASE_TABLE}?on_conflict=sync_event_id"
    payload = {
        "received_at": record.get("received_at"),
        "queue_id": record.get("queue_id"),
        "sync_event_id": record.get("sync_event_id"),
        "transaction_id": record.get("transaction_id"),
        "entity_type": record.get("entity_type"),
        "sent_at": record.get("sent_at"),
        "payload": record.get("payload"),
    }
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "apikey": SUPABASE_SERVICE_ROLE_KEY,
        "Authorization": f"Bearer {SUPABASE_SERVICE_ROLE_KEY}",
        "Prefer": "resolution=ignore-duplicates,return=minimal",
    }

    req = request.Request(endpoint, data=body, headers=headers, method="POST")
    try:
        with request.urlopen(req, timeout=10) as response:
            code = int(getattr(response, "status", 200))
            if 200 <= code < 300:
                return True, ""
            return False, f"Unexpected Supabase status {code}"
    except error.HTTPError as http_error:
        if int(http_error.code) == 409:
            return True, ""
        detail = ""
        try:
            detail = http_error.read().decode("utf-8", errors="replace")
        except Exception:
            detail = http_error.reason or ""
        return False, f"Supabase HTTP {http_error.code}: {detail}"[:500]
    except error.URLError as url_error:
        return False, f"Supabase URL error: {url_error.reason}"[:500]
    except Exception as e:
        return False, f"Supabase write failed: {e}"[:500]


@app.get("/health")
def health() -> Dict[str, Any]:
    return {
        "ok": True,
        "service": "smartpos-cloud-sync-receiver",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "supabase_configured": _supabase_is_configured(),
        "supabase_table": SUPABASE_TABLE,
        "seen_event_count": len(SEEN_EVENT_IDS),
    }


@app.post("/sync")
def receive_sync(
    body: Dict[str, Any],
    authorization: str | None = Header(default=None),
) -> Dict[str, Any]:
    _authorize(authorization or "")

    queue_id = body.get("queue_id")
    entity_type = str(body.get("entity_type") or "").strip()
    payload = body.get("payload")
    sync_event_id = str(body.get("sync_event_id") or "").strip()
    transaction_id = str(body.get("transaction_id") or "").strip()

    if queue_id is None or not entity_type or payload is None:
        raise HTTPException(status_code=400, detail="Invalid payload structure")

    if not sync_event_id:
        payload_dict = payload if isinstance(payload, dict) else {}
        sync_event_id = str(payload_dict.get("sync_event_id") or "").strip()
    if not sync_event_id:
        sync_event_id = f"legacy-{entity_type}-{queue_id}"

    if not transaction_id and isinstance(payload, dict):
        transaction_id = str(payload.get("transaction_id") or "").strip()

    record = {
        "received_at": datetime.utcnow().isoformat() + "Z",
        "queue_id": queue_id,
        "sync_event_id": sync_event_id,
        "transaction_id": transaction_id,
        "entity_type": entity_type,
        "payload": payload,
        "sent_at": body.get("sent_at"),
    }

    duplicate_local = False
    with EVENT_LOCK:
        if sync_event_id in SEEN_EVENT_IDS:
            duplicate_local = True
        else:
            _append_jsonl(record)
            SEEN_EVENT_IDS.add(sync_event_id)

    supabase_ok = False
    supabase_error = ""
    if _supabase_is_configured():
        supabase_ok, supabase_error = _write_supabase(record)
        if not supabase_ok and FAIL_ON_SUPABASE_ERROR:
            raise HTTPException(status_code=502, detail=f"Supabase write failed: {supabase_error}")

    return {
        "ok": True,
        "stored": 0 if duplicate_local else 1,
        "duplicate": duplicate_local,
        "queue_id": queue_id,
        "sync_event_id": sync_event_id,
        "transaction_id": transaction_id,
        "supabase_configured": _supabase_is_configured(),
        "supabase_ok": supabase_ok,
        "supabase_error": supabase_error,
    }

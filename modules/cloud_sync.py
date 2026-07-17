import datetime
import json
import logging
import random
import sqlite3
import threading
import time
import uuid
from urllib import error, request


logger = logging.getLogger(__name__)


class CloudSyncWorker:
    def __init__(
        self,
        db_path,
        endpoint,
        api_key="",
        enabled=False,
        interval_seconds=10,
        timeout_seconds=8,
        batch_size=25,
        max_retries=10,
        retry_base_seconds=4,
        retry_max_seconds=300,
        retry_jitter_seconds=0.75,
    ):
        self.db_path = db_path
        self.endpoint = str(endpoint or "").strip()
        self.api_key = str(api_key or "").strip()
        self.enabled = bool(enabled)
        self.interval_seconds = max(3, int(interval_seconds or 10))
        self.timeout_seconds = max(3, int(timeout_seconds or 8))
        self.batch_size = max(1, int(batch_size or 25))
        self.max_retries = max(1, int(max_retries or 10))

        self.retry_base_seconds = max(1, int(retry_base_seconds or 4))
        self.retry_max_seconds = max(self.retry_base_seconds, int(retry_max_seconds or 300))
        self.retry_jitter_seconds = max(0.0, float(retry_jitter_seconds or 0.0))

        self._stop_event = threading.Event()
        self._thread = None

        self._status_lock = threading.Lock()
        self._sync_lock = threading.Lock()
        self._last_sync_at = None
        self._last_error = ""
        self._last_synced_count = 0

    def _now_str(self):
        return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    def start(self):
        if not self.enabled:
            logger.info("Cloud sync disabled. Local-only mode is active.")
            return
        if not self.endpoint:
            logger.warning("Cloud sync enabled but endpoint is empty. Worker not started.")
            return
        if self._thread and self._thread.is_alive():
            return

        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        logger.info("Cloud sync worker started endpoint=%s", self.endpoint)

    def stop(self):
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.5)
            logger.info("Cloud sync worker stopped.")

    def get_status(self):
        with self._status_lock:
            return {
                "enabled": self.enabled,
                "endpoint_configured": bool(self.endpoint),
                "last_sync_at": self._last_sync_at,
                "last_error": self._last_error,
                "last_synced_count": self._last_synced_count,
            }

    def sync_now(self):
        if not self.enabled:
            return False, "Cloud sync is disabled."
        if not self.endpoint:
            return False, "Cloud sync endpoint is missing."

        try:
            with self._sync_lock:
                synced_count = self._sync_once()
            self._set_status(synced_count=synced_count, error_message="")
            return True, f"Synced {synced_count} record(s)."
        except Exception as sync_error:
            logger.warning("Cloud sync manual run error: %s", sync_error)
            self._set_status(error_message=str(sync_error))
            return False, str(sync_error)

    def _set_status(self, synced_count=None, error_message=None):
        with self._status_lock:
            if synced_count is not None:
                self._last_synced_count = int(synced_count)
                if synced_count > 0:
                    self._last_sync_at = self._now_str()
            if error_message is not None:
                self._last_error = str(error_message or "")[:500]

    def _run_loop(self):
        while not self._stop_event.is_set():
            try:
                with self._sync_lock:
                    synced_count = self._sync_once()
                # Automatic pulling is disabled. Pulls are triggered via the Admin Dashboard.
                if synced_count > 0:
                    self._set_status(synced_count=synced_count, error_message="")
                    logger.info("Syncing: Pushed %d records", synced_count)
                    
            except Exception as sync_error:
                logger.warning("Cloud sync loop error: %s", sync_error)
                self._set_status(error_message=str(sync_error))

            remaining = float(self.interval_seconds)
            while remaining > 0 and not self._stop_event.is_set():
                step = min(1.0, remaining)
                time.sleep(step)
                remaining -= step

    def _pull_once(self):
        try:
            from modules.db_manager import DatabaseManager
            db = DatabaseManager(self.db_path)
            
            return db.pull_all_products()
        except Exception as e:
            logger.error("Cloud sync _pull_once error: %s", e)
            return False, str(e)

    def _connect(self):
        conn = sqlite3.connect(self.db_path, timeout=10, isolation_level=None)
        conn.execute("PRAGMA busy_timeout=5000")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _compute_backoff_seconds(self, retry_count):
        # retry_count is the number of failed attempts so far.
        exp_delay = self.retry_base_seconds * (2 ** max(0, int(retry_count)))
        bounded = min(float(self.retry_max_seconds), float(exp_delay))
        if self.retry_jitter_seconds > 0:
            bounded += random.uniform(0.0, self.retry_jitter_seconds)
        return max(1.0, bounded)

    def _format_retry_time(self, delay_seconds):
        next_ts = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=float(delay_seconds))
        return next_ts.strftime("%Y-%m-%d %H:%M:%S")

    def _sync_once(self):
        conn = self._connect()
        try:
            now = self._now_str()
            rows = conn.execute(
                """
                SELECT id, sync_event_id, transaction_id, entity_type, payload_json, retry_count
                FROM sync_queue
                WHERE status IN ('pending', 'failed')
                  AND retry_count < ?
                  AND (next_attempt_at IS NULL OR next_attempt_at <= ?)
                ORDER BY id ASC
                LIMIT ?
                """,
                (self.max_retries, now, self.batch_size),
            ).fetchall()

            if not rows:
                return 0

            synced_count = 0
            for row in rows:
                queue_id = int(row[0])
                sync_event_id = str(row[1] or "").strip()
                transaction_id = str(row[2] or "").strip()
                entity_type = str(row[3] or "generic")
                payload_json = str(row[4] or "{}")
                retry_count = int(row[5] or 0)

                try:
                    payload = json.loads(payload_json)
                    if not isinstance(payload, dict):
                        payload = {}
                except json.JSONDecodeError as decode_error:
                    self._mark_failed(
                        conn,
                        queue_id,
                        retry_count,
                        f"Invalid JSON payload: {decode_error}",
                        permanent=True,
                    )
                    continue

                if not transaction_id:
                    transaction_id = str(payload.get("transaction_id") or "").strip()

                if not sync_event_id:
                    sync_event_id = str(payload.get("sync_event_id") or "").strip() or uuid.uuid4().hex
                    conn.execute(
                        """
                        UPDATE sync_queue
                        SET sync_event_id=?, transaction_id=COALESCE(NULLIF(transaction_id, ''), ?),
                            updated_at=?
                        WHERE id=?
                        """,
                        (sync_event_id, transaction_id, now, queue_id),
                    )

                success, error_message = self._post_record(
                    queue_id,
                    sync_event_id,
                    transaction_id,
                    entity_type,
                    payload,
                )
                if success:
                    self._mark_synced(conn, queue_id)
                    synced_count += 1
                    continue

                self._mark_failed(conn, queue_id, retry_count, error_message)

            return synced_count
        finally:
            conn.close()

    def _post_record(self, queue_id, sync_event_id, transaction_id, entity_type, payload):
        body = {
            "queue_id": int(queue_id),
            "sync_event_id": str(sync_event_id),
            "transaction_id": str(transaction_id or ""),
            "entity_type": str(entity_type or "generic"),
            "payload": payload,
            "sent_at": self._now_str(),
        }
        encoded_body = json.dumps(body, ensure_ascii=True).encode("utf-8")
        
        logger.info("CloudSyncWorker Sending payload: %s", json.dumps(payload))


        headers = {
            "Content-Type": "application/json",
            "User-Agent": "SmartPOS-CloudSync/2.0",
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        req = request.Request(self.endpoint, data=encoded_body, headers=headers, method="POST")
        try:
            with request.urlopen(req, timeout=self.timeout_seconds) as response:
                status_code = int(getattr(response, "status", 200))
                if 200 <= status_code < 300:
                    logger.info(
                        "Cloud sync success queue_id=%s sync_event_id=%s tx_id=%s status=%s",
                        queue_id,
                        sync_event_id,
                        transaction_id,
                        status_code,
                    )
                    return True, ""
                return False, f"Unexpected status code: {status_code}"
        except error.HTTPError as http_error:
            if int(http_error.code) == 409:
                # Receiver reports duplicate sync_event_id; treat as synced.
                logger.info(
                    "Cloud sync duplicate accepted queue_id=%s sync_event_id=%s tx_id=%s",
                    queue_id,
                    sync_event_id,
                    transaction_id,
                )
                return True, ""
            detail = ""
            try:
                detail = http_error.read().decode("utf-8", errors="replace")
            except Exception:
                detail = str(http_error.reason)
            return False, f"HTTP {http_error.code}: {detail}"[:500]
        except error.URLError as url_error:
            return False, f"URL error: {url_error.reason}"[:500]
        except Exception as unknown_error:
            return False, f"Request failed: {unknown_error}"[:500]

    def _mark_synced(self, conn, queue_id):
        synced_at = self._now_str()
        conn.execute(
            """
            UPDATE sync_queue
            SET status='synced', synced_at=?, updated_at=?,
                next_attempt_at=NULL, last_error=NULL
            WHERE id=?
            """,
            (synced_at, synced_at, int(queue_id)),
        )

    def _mark_failed(self, conn, queue_id, retry_count, error_message, permanent=False):
        next_retry_count = int(retry_count) + 1
        safe_error = str(error_message or "")[:500]
        now = self._now_str()

        should_permanent = bool(permanent) or next_retry_count >= self.max_retries
        if should_permanent:
            conn.execute(
                """
                UPDATE sync_queue
                SET status='permanent_failed', retry_count=?, last_error=?,
                    next_attempt_at=NULL, updated_at=?
                WHERE id=?
                """,
                (next_retry_count, safe_error, now, int(queue_id)),
            )
            logger.warning(
                "Cloud sync permanent failure queue_id=%s retries=%s error=%s",
                queue_id,
                next_retry_count,
                safe_error,
            )
            return

        delay_seconds = self._compute_backoff_seconds(retry_count)
        next_attempt_at = self._format_retry_time(delay_seconds)
        conn.execute(
            """
            UPDATE sync_queue
            SET status='failed', retry_count=?, last_error=?,
                next_attempt_at=?, updated_at=?
            WHERE id=?
            """,
            (next_retry_count, safe_error, next_attempt_at, now, int(queue_id)),
        )
        logger.warning(
            "Cloud sync failure queue_id=%s retries=%s next_retry_at=%s error=%s",
            queue_id,
            next_retry_count,
            next_attempt_at,
            safe_error,
        )

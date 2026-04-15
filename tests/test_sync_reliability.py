import sqlite3
import threading
import time

from modules.cloud_sync import CloudSyncWorker
from modules.db_manager import DatabaseManager


def _queue_rows(db):
    with sqlite3.connect(db.db_path) as conn:
        return conn.execute(
            "SELECT id, sync_event_id, transaction_id, status, retry_count, next_attempt_at FROM sync_queue ORDER BY id ASC"
        ).fetchall()


def test_sync_enqueue_is_idempotent_by_event_and_transaction(tmp_path):
    db = DatabaseManager(db_path=str(tmp_path / "sync_idempotent.db"))

    payload = {
        "timestamp": "2026-01-01 00:00:00",
        "transaction_id": "TX-DEDUPE-1",
        "sync_event_id": "event-fixed-1",
        "payment_method": "Cash",
        "seller": {"pin": "1111", "name": "Seller", "role": "Seller"},
        "items": [{"product_name": "Apple", "weight": 0.2, "total_price": 30.0}],
    }

    first_id = db.enqueue_sync_record(
        "sales_transaction",
        payload,
        sync_event_id="event-fixed-1",
        transaction_id="TX-DEDUPE-1",
    )
    second_id = db.enqueue_sync_record(
        "sales_transaction",
        payload,
        sync_event_id="event-fixed-1",
        transaction_id="TX-DEDUPE-1",
    )
    third_id = db.enqueue_sync_record(
        "sales_transaction",
        payload,
        sync_event_id="event-fixed-2",
        transaction_id="TX-DEDUPE-1",
    )

    assert first_id == second_id
    assert third_id == first_id

    rows = _queue_rows(db)
    assert len(rows) == 1
    assert rows[0][1] == "event-fixed-1"
    assert rows[0][2] == "TX-DEDUPE-1"


def test_cloud_retry_transitions_to_permanent_failed(tmp_path):
    db = DatabaseManager(db_path=str(tmp_path / "sync_retry.db"))

    db.enqueue_sync_record(
        "sales_transaction",
        {
            "timestamp": "2026-01-01 00:00:00",
            "transaction_id": "TX-RETRY-1",
            "sync_event_id": "event-retry-1",
            "payment_method": "Cash",
            "seller": {"pin": "1111", "name": "Seller", "role": "Seller"},
            "items": [{"product_name": "Apple", "weight": 0.2, "total_price": 30.0}],
        },
        sync_event_id="event-retry-1",
        transaction_id="TX-RETRY-1",
    )

    worker = CloudSyncWorker(
        db_path=db.db_path,
        endpoint="http://127.0.0.1:9/sync",
        enabled=True,
        max_retries=2,
        retry_base_seconds=1,
        retry_max_seconds=1,
        retry_jitter_seconds=0,
    )

    worker._sync_once()

    with sqlite3.connect(db.db_path) as conn:
        conn.execute("UPDATE sync_queue SET next_attempt_at='2000-01-01 00:00:00'")
        conn.commit()

    worker._sync_once()

    rows = _queue_rows(db)
    assert len(rows) == 1
    assert rows[0][3] == "permanent_failed"
    assert int(rows[0][4]) >= 2


def test_sync_does_not_hold_write_lock_while_posting(tmp_path):
    db = DatabaseManager(db_path=str(tmp_path / "sync_non_blocking.db"))

    db.enqueue_sync_record(
        "sales_transaction",
        {
            "timestamp": "2026-01-01 00:00:00",
            "transaction_id": "TX-NONBLOCK-1",
            "sync_event_id": "event-nonblock-1",
            "payment_method": "Cash",
            "seller": {"pin": "1111", "name": "Seller", "role": "Seller"},
            "items": [{"product_name": "Apple", "weight": 0.2, "total_price": 30.0}],
        },
        sync_event_id="event-nonblock-1",
        transaction_id="TX-NONBLOCK-1",
    )

    worker = CloudSyncWorker(
        db_path=db.db_path,
        endpoint="http://127.0.0.1:9/sync",
        enabled=True,
        max_retries=2,
        retry_base_seconds=1,
        retry_max_seconds=1,
        retry_jitter_seconds=0,
    )

    post_started = threading.Event()

    def _slow_success_post(*args, **kwargs):
        post_started.set()
        time.sleep(0.6)
        return True, ""

    worker._post_record = _slow_success_post

    sync_thread = threading.Thread(target=worker._sync_once)
    sync_thread.start()
    assert post_started.wait(timeout=1.0) is True

    started_at = time.perf_counter()
    db.update_product("Apple", 150.0, 99.0)
    write_elapsed = time.perf_counter() - started_at

    sync_thread.join(timeout=2.0)
    assert sync_thread.is_alive() is False
    assert write_elapsed < 0.35

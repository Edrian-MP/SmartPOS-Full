import sqlite3

from modules.db_manager import DatabaseManager


def test_manual_retry_reset_for_permanent_failures(tmp_path):
    db = DatabaseManager(db_path=str(tmp_path / "crash_recovery.db"))

    queue_id = db.enqueue_sync_record(
        "sales_transaction",
        {
            "timestamp": "2026-01-01 00:00:00",
            "transaction_id": "TX-MANUAL-RETRY",
            "sync_event_id": "event-manual-retry",
            "payment_method": "Cash",
            "seller": {"pin": "1111", "name": "Seller", "role": "Seller"},
            "items": [{"product_name": "Orange", "weight": 0.2, "total_price": 24.0}],
        },
        sync_event_id="event-manual-retry",
        transaction_id="TX-MANUAL-RETRY",
    )

    with sqlite3.connect(db.db_path) as conn:
        conn.execute(
            """
            UPDATE sync_queue
            SET status='permanent_failed', retry_count=99, last_error='forced'
            WHERE id=?
            """,
            (queue_id,),
        )
        conn.commit()

    reset_count = db.retry_permanently_failed_sync(queue_id=queue_id)
    assert reset_count == 1

    with sqlite3.connect(db.db_path) as conn:
        row = conn.execute(
            "SELECT status, retry_count, last_error, next_attempt_at FROM sync_queue WHERE id=?",
            (queue_id,),
        ).fetchone()

    assert row[0] == "pending"
    assert int(row[1]) == 0
    assert row[2] is None
    assert row[3] is not None


def test_retry_failed_sync_resets_failed_and_permanent_rows(tmp_path):
    db = DatabaseManager(db_path=str(tmp_path / "crash_recovery_retry_failed.db"))

    failed_id = db.enqueue_sync_record(
        "sales_transaction",
        {
            "timestamp": "2026-01-01 00:00:00",
            "transaction_id": "TX-FAILED-1",
            "sync_event_id": "event-failed-1",
            "payment_method": "Cash",
            "seller": {"pin": "1111", "name": "Seller", "role": "Seller"},
            "items": [{"product_name": "Orange", "weight": 0.2, "total_price": 24.0}],
        },
        sync_event_id="event-failed-1",
        transaction_id="TX-FAILED-1",
    )
    permanent_id = db.enqueue_sync_record(
        "sales_transaction",
        {
            "timestamp": "2026-01-01 00:00:00",
            "transaction_id": "TX-PERM-1",
            "sync_event_id": "event-perm-1",
            "payment_method": "Cash",
            "seller": {"pin": "1111", "name": "Seller", "role": "Seller"},
            "items": [{"product_name": "Orange", "weight": 0.2, "total_price": 24.0}],
        },
        sync_event_id="event-perm-1",
        transaction_id="TX-PERM-1",
    )

    with sqlite3.connect(db.db_path) as conn:
        conn.execute(
            "UPDATE sync_queue SET status='failed', retry_count=3, last_error='failed-msg' WHERE id=?",
            (failed_id,),
        )
        conn.execute(
            "UPDATE sync_queue SET status='permanent_failed', retry_count=9, last_error='perm-msg' WHERE id=?",
            (permanent_id,),
        )
        conn.commit()

    failed_rows = db.get_failed_sync_items(limit=10, include_permanent=True)
    failed_ids = {int(row["id"]) for row in failed_rows}
    assert failed_id in failed_ids
    assert permanent_id in failed_ids

    reset_count = db.retry_failed_sync(limit=20, include_permanent=True)
    assert reset_count == 2

    with sqlite3.connect(db.db_path) as conn:
        rows = conn.execute(
            "SELECT id, status, retry_count, last_error, next_attempt_at FROM sync_queue WHERE id IN (?, ?) ORDER BY id",
            (failed_id, permanent_id),
        ).fetchall()

    assert rows[0][1] == "pending"
    assert int(rows[0][2]) == 0
    assert rows[0][3] is None
    assert rows[0][4] is not None
    assert rows[1][1] == "pending"
    assert int(rows[1][2]) == 0
    assert rows[1][3] is None
    assert rows[1][4] is not None

import sqlite3
import threading
import time

from modules.checkout_service import CheckoutService, PrintRetryWorker
from modules.cloud_sync import CloudSyncWorker
from modules.db_manager import DatabaseManager


class OkPrinter:
    def print_receipt(self, *args, **kwargs):
        return True


def test_print_retry_worker_start_stop(tmp_path):
    db = DatabaseManager(db_path=str(tmp_path / "worker.db"))
    service = CheckoutService(db, OkPrinter())
    worker = PrintRetryWorker(service, interval_seconds=5, batch_size=2)

    worker.start()
    assert worker._thread is not None
    assert worker._thread.is_alive()

    worker.stop()
    assert not worker._thread.is_alive()


def test_cloud_sync_worker_start_stop(tmp_path):
    db = DatabaseManager(db_path=str(tmp_path / "cloud_worker.db"))
    worker = CloudSyncWorker(
        db_path=db.db_path,
        endpoint="http://127.0.0.1:9/sync",
        enabled=True,
        interval_seconds=3,
    )

    worker.start()
    assert worker._thread is not None
    assert worker._thread.is_alive()

    worker.stop()
    assert not worker._thread.is_alive()


def test_sqlite_busy_timeout_handles_short_writer_lock(tmp_path):
    db = DatabaseManager(db_path=str(tmp_path / "locking.db"))

    lock_conn = sqlite3.connect(db.db_path, timeout=10, isolation_level=None)
    lock_conn.execute("BEGIN IMMEDIATE")

    result = {"ok": None}

    def _writer():
        result["ok"] = db.add_product("Lock Test Item", 50.0, 2.0)

    t = threading.Thread(target=_writer)
    t.start()

    time.sleep(0.4)
    lock_conn.commit()
    lock_conn.close()

    t.join(timeout=3.0)

    assert t.is_alive() is False
    assert result["ok"] is True

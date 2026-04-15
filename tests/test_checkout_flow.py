import sqlite3

import pytest

from modules.checkout_service import CheckoutService
from modules.db_manager import DatabaseManager


class AlwaysFailPrinter:
    def print_receipt(self, *args, **kwargs):
        raise RuntimeError("printer-offline")


class AlwaysOkPrinter:
    def print_receipt(self, *args, **kwargs):
        return True


@pytest.fixture()
def db(tmp_path):
    db_path = tmp_path / "smart_pos_test.db"
    return DatabaseManager(db_path=str(db_path))


def _stock_for(db, product_name):
    with sqlite3.connect(db.db_path) as conn:
        row = conn.execute(
            "SELECT stock FROM products WHERE LOWER(TRIM(name))=LOWER(TRIM(?)) LIMIT 1",
            (product_name,),
        ).fetchone()
    return float(row[0] if row else 0.0)


def test_checkout_is_saved_even_if_print_fails(db):
    service = CheckoutService(db, AlwaysFailPrinter())
    before_stock = _stock_for(db, "Apple")

    result = service.complete_checkout(
        cart=[{"name": "Apple", "weight": 0.5, "total": 75.0}],
        total=75.0,
        tendered=100.0,
        payment_method="Cash",
        user_info={"pin": "1111", "name": "Seller", "role": "Seller"},
        transaction_id="TEST-TX-PRINT-FAIL",
    )

    assert result["ok"] is True
    assert result["print_ok"] is False

    details = db.get_transaction_details("TEST-TX-PRINT-FAIL")
    assert len(details) == 1

    after_stock = _stock_for(db, "Apple")
    assert after_stock == pytest.approx(before_stock - 0.5, abs=1e-6)

    job = db.get_print_job("TEST-TX-PRINT-FAIL")
    assert job is not None
    assert job["status"] == "failed"
    assert int(job["retry_count"]) >= 1


def test_checkout_rejects_insufficient_stock_without_partial_write(db):
    db.update_product("Apple", 150.0, 0.05)
    service = CheckoutService(db, AlwaysOkPrinter())

    with pytest.raises(ValueError):
        service.complete_checkout(
            cart=[{"name": "Apple", "weight": 0.5, "total": 75.0}],
            total=75.0,
            tendered=100.0,
            payment_method="Cash",
            user_info={"pin": "1111", "name": "Seller", "role": "Seller"},
            transaction_id="TEST-TX-NO-STOCK",
        )

    details = db.get_transaction_details("TEST-TX-NO-STOCK")
    assert details == []

    final_stock = _stock_for(db, "Apple")
    assert final_stock == pytest.approx(0.05, abs=1e-6)


def test_pending_print_job_can_be_replayed(db):
    failing_service = CheckoutService(db, AlwaysFailPrinter())

    failing_service.complete_checkout(
        cart=[{"name": "Banana", "weight": 0.3, "total": 24.0}],
        total=24.0,
        tendered=50.0,
        payment_method="Cash",
        user_info={"pin": "1111", "name": "Seller", "role": "Seller"},
        transaction_id="TEST-TX-REPLAY",
    )

    with sqlite3.connect(db.db_path) as conn:
        conn.execute(
            "UPDATE print_jobs SET next_attempt_at='2000-01-01 00:00:00' WHERE transaction_id='TEST-TX-REPLAY'"
        )
        conn.commit()

    replay_service = CheckoutService(db, AlwaysOkPrinter())
    printed_count, failed_count = replay_service.replay_pending_print_jobs(limit=5)

    assert printed_count == 1
    assert failed_count == 0

    job = db.get_print_job("TEST-TX-REPLAY")
    assert job["status"] == "printed"

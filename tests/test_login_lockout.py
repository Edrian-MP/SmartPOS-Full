import sqlite3

from modules.db_manager import DatabaseManager


def test_login_lockout_thresholds(tmp_path):
    db_path = tmp_path / "lockout.db"
    db = DatabaseManager(db_path=str(db_path))

    state = db.record_failed_pin_attempt("1111", 3, 5, 30)
    assert state["failed_count"] == 1
    assert state["lock_until"] is None
    assert state["admin_locked"] is False

    state = db.record_failed_pin_attempt("1111", 3, 5, 30)
    assert state["failed_count"] == 2
    assert state["lock_until"] is None

    state = db.record_failed_pin_attempt("1111", 3, 5, 30)
    assert state["failed_count"] == 3
    assert state["lock_until"] is not None
    assert state["admin_locked"] is False

    with sqlite3.connect(db.db_path) as conn:
        conn.execute(
            "UPDATE login_lockouts SET lock_until='2000-01-01 00:00:00' WHERE pin_key='1111'"
        )
        conn.commit()

    state = db.get_pin_lockout_state("1111")
    assert state["lock_until"] is None
    assert state["failed_count"] == 3

    state = db.record_failed_pin_attempt("1111", 3, 5, 30)
    assert state["failed_count"] == 4
    assert state["admin_locked"] is False

    state = db.record_failed_pin_attempt("1111", 3, 5, 30)
    assert state["failed_count"] == 5
    assert state["admin_locked"] is True
    assert state["lock_until"] is None

    db_reopen = DatabaseManager(db_path=str(db_path))
    state = db_reopen.get_pin_lockout_state("1111")
    assert state["admin_locked"] is True
    assert state["failed_count"] == 5


def test_login_lockout_reset(tmp_path):
    db_path = tmp_path / "lockout_reset.db"
    db = DatabaseManager(db_path=str(db_path))

    db.record_failed_pin_attempt("1111", 3, 5, 30)
    db.reset_pin_lockout("1111")

    state = db.get_pin_lockout_state("1111")
    assert state["failed_count"] == 0
    assert state["lock_until"] is None
    assert state["admin_locked"] is False

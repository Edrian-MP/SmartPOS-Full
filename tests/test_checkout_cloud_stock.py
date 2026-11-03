"""
Isolated regression test: checkout with local stock=0, cloud_stock=10.

Scenario:
  - Product "Okra": local stock = 0, cloud_stock = 10
  - Sale weight = 0.45 kg
  - Expected: checkout succeeds
  - Expected: local stock remains non-negative (clamped at 0)
  - Expected: cloud_stock decremented to 9.55

Run with:
    .venv/bin/python tests/test_checkout_cloud_stock.py
"""

import os
import sys
import tempfile
import unittest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Provide a temporary DB path before importing DatabaseManager
_tmp_db_fd, _tmp_db_path = tempfile.mkstemp(suffix=".db", prefix="smartpos_test_")
os.close(_tmp_db_fd)

import config as _cfg
_cfg.DB_PATH = _tmp_db_path


class TestCheckoutCloudStock(unittest.TestCase):
    """Validate that checkout correctly uses cloud_stock when local stock is 0."""

    def setUp(self):
        from modules.db_manager import DatabaseManager

        self.db_path = _tmp_db_path
        self.db = DatabaseManager(self.db_path)

        with self.db._transaction() as conn:
            conn.execute("DELETE FROM sync_queue")
            conn.execute("DELETE FROM sales")
            conn.execute("DELETE FROM transactions")
            conn.execute("DELETE FROM products WHERE LOWER(TRIM(name)) = 'okra'")
            conn.execute(
                """
                INSERT INTO products (name, price, stock, cloud_stock, deleted)
                VALUES ('Okra', 50.00, 0.0, 10.0, 0)
                """
            )

    def tearDown(self):
        self.db.close()

    def _get_product_row(self, name):
        with self.db._connection() as conn:
            return conn.execute(
                "SELECT name, price, stock, cloud_stock FROM products "
                "WHERE LOWER(TRIM(name)) = LOWER(TRIM(?)) AND deleted = 0 LIMIT 1",
                (name,),
            ).fetchone()

    def test_checkout_uses_cloud_stock_when_local_is_zero(self):
        """Checkout must succeed when local stock=0 but cloud_stock=10."""
        row = self._get_product_row("Okra")
        self.assertIsNotNone(row, "Okra product not found before checkout")
        self.assertEqual(float(row[2]), 0.0, "Pre-condition: local stock should be 0")
        self.assertEqual(float(row[3]), 10.0, "Pre-condition: cloud_stock should be 10")

        cart = [{"name": "Okra", "weight": 0.45, "total": round(50.00 * 0.45, 2)}]
        result = self.db.create_checkout_transaction(
            cart,
            payment_method="Cash",
            transaction_id="TEST-TX-001",
        )

        self.assertIn("transaction_id", result)
        self.assertEqual(result["transaction_id"], "TEST-TX-001")

    def test_local_stock_remains_nonnegative_after_checkout(self):
        """Local stock column must never go below 0."""
        cart = [{"name": "Okra", "weight": 0.45, "total": round(50.00 * 0.45, 2)}]
        self.db.create_checkout_transaction(
            cart,
            payment_method="Cash",
            transaction_id="TEST-TX-002",
        )

        row = self._get_product_row("Okra")
        local_stock = float(row[2])
        self.assertGreaterEqual(local_stock, 0.0,
                                f"Local stock went negative: {local_stock}")

    def test_cloud_stock_decremented_after_checkout(self):
        """cloud_stock must be reduced by the sale weight."""
        cart = [{"name": "Okra", "weight": 0.45, "total": round(50.00 * 0.45, 2)}]
        self.db.create_checkout_transaction(
            cart,
            payment_method="Cash",
            transaction_id="TEST-TX-003",
        )

        row = self._get_product_row("Okra")
        cloud_stock_after = float(row[3])
        expected = round(10.0 - 0.45, 10)
        self.assertAlmostEqual(
            cloud_stock_after,
            expected,
            places=5,
            msg=f"cloud_stock should be ~9.55 but got {cloud_stock_after}",
        )

    def test_checkout_fails_when_both_stocks_insufficient(self):
        """Checkout must raise ValueError when cloud_stock < requested weight."""
        with self.db._transaction() as conn:
            conn.execute(
                "UPDATE products SET cloud_stock = 0.1 WHERE LOWER(TRIM(name)) = 'okra'"
            )

        cart = [{"name": "Okra", "weight": 0.45, "total": round(50.00 * 0.45, 2)}]
        with self.assertRaises(ValueError, msg="Should raise Insufficient stock"):
            self.db.create_checkout_transaction(
                cart,
                payment_method="Cash",
                transaction_id="TEST-TX-004",
            )

    def test_get_all_products_returns_three_tuple(self):
        """get_all_products() must still return (name, price, stock) 3-tuples."""
        products = self.db.get_all_products()
        for row in products:
            self.assertEqual(
                len(row),
                3,
                f"Expected 3-tuple (name, price, stock), got {len(row)}-tuple: {row}",
            )

    def test_get_all_products_okra_shows_cloud_stock(self):
        """get_all_products() should present cloud_stock as the stock value for Okra."""
        products = self.db.get_all_products()
        okra = next(
            (row for row in products if str(row[0]).strip().lower() == "okra"), None
        )
        self.assertIsNotNone(okra, "Okra not found in get_all_products()")
        self.assertEqual(float(okra[2]), 10.0,
                         "get_all_products() should return cloud_stock=10 for Okra")

    def test_local_stock_only_product_still_works(self):
        """Products without cloud_stock should still deduct from local stock normally."""
        with self.db._transaction() as conn:
            conn.execute(
                """
                INSERT INTO products (name, price, stock, cloud_stock, deleted)
                VALUES ('Tomato', 40.00, 5.0, NULL, 0)
                """
            )

        cart = [{"name": "Tomato", "weight": 1.0, "total": 40.00}]
        self.db.create_checkout_transaction(
            cart,
            payment_method="Cash",
            transaction_id="TEST-TX-005",
        )

        row = self._get_product_row("Tomato")
        local_stock_after = float(row[2])
        self.assertAlmostEqual(local_stock_after, 4.0, places=5,
                               msg=f"Local-only product: expected stock=4.0, got {local_stock_after}")

    def test_set_cloud_stock_preserves_unsynced_pending_sales(self):
        """When Supabase returns old pre-sale baseline, pending unsynced sales must not be wiped out."""
        cart = [{"name": "Okra", "weight": 0.45, "total": round(50.00 * 0.45, 2)}]
        self.db.create_checkout_transaction(
            cart,
            payment_method="Cash",
            transaction_id="TEST-TX-006",
        )

        row = self._get_product_row("Okra")
        self.assertAlmostEqual(float(row[3]), 9.55, places=5)

        # Simulate Supabase polling: Supabase still has 10.0 because sale has not synced yet
        self.db.set_cloud_stock("Okra", 10.0)

        # Stock must STILL be 9.55, NOT reset to 10.0
        row_after_poll = self._get_product_row("Okra")
        self.assertAlmostEqual(float(row_after_poll[3]), 9.55, places=5,
                               msg=f"Expected cloud_stock to remain 9.55 after polling with pending sales, got {row_after_poll[3]}")


if __name__ == "__main__":
    unittest.main(verbosity=2)


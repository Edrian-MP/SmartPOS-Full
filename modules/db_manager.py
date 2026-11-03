import datetime
import json
import logging
import os
import sqlite3
import uuid
import urllib.error
import urllib.request
from urllib.parse import quote
from contextlib import contextmanager

from config import DB_PATH

logger = logging.getLogger(__name__)


def _utc_now_str():
    return _utc_now().strftime("%Y-%m-%d %H:%M:%S")


def _utc_now():
    return datetime.datetime.now(datetime.timezone.utc)


def _parse_utc_timestamp(value):
    if not value:
        return None
    try:
        return datetime.datetime.strptime(str(value), "%Y-%m-%d %H:%M:%S").replace(
            tzinfo=datetime.timezone.utc
        )
    except (TypeError, ValueError):
        return None


class DatabaseManager:
    def __init__(self, db_path=None):
        self.db_path = str(db_path or DB_PATH)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._initialize_database()

    def close(self):
        # Compatibility: no persistent connection to close.
        return

    def _connect(self):
        conn = sqlite3.connect(self.db_path, timeout=10, isolation_level=None)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA synchronous=NORMAL")
        return conn

    @contextmanager
    def _connection(self):
        conn = self._connect()
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def _transaction(self):
        with self._connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                yield conn
            except Exception:
                conn.rollback()
                raise
            else:
                conn.commit()

    def _initialize_database(self):
        with self._transaction() as conn:
            self.create_tables(conn)
            self.check_schema_updates(conn)
            self._create_post_migration_objects(conn)
            self.seed_data(conn)

    def run_integrity_check(self):
        with self._connection() as conn:
            row = conn.execute("PRAGMA integrity_check").fetchone()
            result = str(row[0] if row else "unknown")
            return result.lower() == "ok", result

    def create_tables(self, conn):
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL CHECK(price >= 0),
                stock REAL NOT NULL CHECK(stock >= 0),
                image_path TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                transaction_id TEXT NOT NULL,
                sync_event_id TEXT NOT NULL DEFAULT '',
                product_name TEXT NOT NULL,
                weight REAL NOT NULL CHECK(weight > 0),
                total_price REAL NOT NULL CHECK(total_price >= 0),
                payment_method TEXT NOT NULL DEFAULT 'Cash',
                seller_pin TEXT NOT NULL DEFAULT '',
                seller_name TEXT NOT NULL DEFAULT 'Unknown',
                seller_role TEXT NOT NULL DEFAULT 'Unknown'
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_id TEXT NOT NULL UNIQUE,
                sync_event_id TEXT NOT NULL UNIQUE,
                timestamp TEXT NOT NULL,
                payment_method TEXT NOT NULL,
                seller_pin TEXT NOT NULL DEFAULT '',
                seller_name TEXT NOT NULL DEFAULT 'Unknown',
                seller_role TEXT NOT NULL DEFAULT 'Unknown',
                total_amount REAL NOT NULL CHECK(total_amount >= 0),
                print_status TEXT NOT NULL DEFAULT 'pending',
                print_retry_count INTEGER NOT NULL DEFAULT 0,
                last_print_error TEXT,
                last_print_attempt_at TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                pin TEXT PRIMARY KEY,
                role TEXT NOT NULL,
                name TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS inventory_adjustments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                quantity REAL NOT NULL,
                adjustment_type TEXT NOT NULL,
                notes TEXT,
                timestamp TEXT NOT NULL,
                client_id TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS login_lockouts (
                pin_key TEXT PRIMARY KEY,
                failed_count INTEGER NOT NULL DEFAULT 0,
                lock_until TEXT,
                admin_locked INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sync_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sync_event_id TEXT,
                transaction_id TEXT,
                entity_type TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                retry_count INTEGER NOT NULL DEFAULT 0,
                next_attempt_at TEXT,
                last_error TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT,
                synced_at TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS print_jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_id TEXT NOT NULL UNIQUE,
                payload_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                retry_count INTEGER NOT NULL DEFAULT 0,
                next_attempt_at TEXT,
                last_error TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                printed_at TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sync_state (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS applied_adjustments (
                client_id TEXT PRIMARY KEY,
                applied_at TEXT NOT NULL
            )
            """
        )

    def _create_post_migration_objects(self, conn):
        conn.execute("CREATE INDEX IF NOT EXISTS idx_sales_timestamp ON sales(timestamp)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_sales_transaction_id ON sales(transaction_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_sales_sync_event_id ON sales(sync_event_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_sales_product_name ON sales(product_name)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_products_name_norm ON products(LOWER(TRIM(name)))")

        conn.execute("CREATE INDEX IF NOT EXISTS idx_sync_queue_status ON sync_queue(status)")
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_sync_queue_due ON sync_queue(status, next_attempt_at, id)"
        )
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS ux_sync_queue_sync_event_id "
            "ON sync_queue(sync_event_id) WHERE sync_event_id IS NOT NULL AND TRIM(sync_event_id) <> ''"
        )

        self._deduplicate_sync_queue_sales_events(conn)
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS ux_sync_queue_sales_tx "
            "ON sync_queue(entity_type, transaction_id) "
            "WHERE entity_type='sales_transaction' AND transaction_id IS NOT NULL AND TRIM(transaction_id) <> ''"
        )

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_print_jobs_due ON print_jobs(status, next_attempt_at, id)"
        )

        conn.execute(
            """
            CREATE TRIGGER IF NOT EXISTS trg_products_stock_nonnegative_insert
            BEFORE INSERT ON products
            WHEN NEW.stock < 0 OR NEW.price < 0
            BEGIN
                SELECT RAISE(ABORT, 'invalid_product_values');
            END
            """
        )
        conn.execute(
            """
            CREATE TRIGGER IF NOT EXISTS trg_products_stock_nonnegative_update
            BEFORE UPDATE OF stock, price ON products
            WHEN NEW.stock < 0 OR NEW.price < 0
            BEGIN
                SELECT RAISE(ABORT, 'invalid_product_values');
            END
            """
        )

    def check_schema_updates(self, conn):
        self._ensure_column(conn, "products", "deleted", "INTEGER NOT NULL DEFAULT 0")
        self._ensure_column(conn, "products", "cloud_stock", "REAL")
        self._ensure_column(conn, "sales", "payment_method", "TEXT NOT NULL DEFAULT 'Cash'")
        self._ensure_column(conn, "sales", "seller_pin", "TEXT NOT NULL DEFAULT ''")
        self._ensure_column(conn, "sales", "seller_name", "TEXT NOT NULL DEFAULT 'Unknown'")
        self._ensure_column(conn, "sales", "seller_role", "TEXT NOT NULL DEFAULT 'Unknown'")
        self._ensure_column(conn, "sales", "sync_event_id", "TEXT NOT NULL DEFAULT ''")
        self._ensure_column(conn, "inventory_adjustments", "notes", "TEXT")
        self._ensure_column(conn, "inventory_adjustments", "client_id", "TEXT")
        self._ensure_column(conn, "applied_adjustments", "applied_at", "TEXT")

        self._ensure_column(conn, "sync_queue", "sync_event_id", "TEXT")
        self._ensure_column(conn, "sync_queue", "transaction_id", "TEXT")
        self._ensure_column(conn, "sync_queue", "next_attempt_at", "TEXT")
        self._ensure_column(conn, "sync_queue", "updated_at", "TEXT")

        self._backfill_sync_queue_fields(conn)
        self._backfill_transactions_from_sales(conn)

    def _ensure_column(self, conn, table_name, column_name, column_sql):
        rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
        existing = {str(row[1]) for row in rows}
        if column_name in existing:
            return

        logger.info("Updating schema: adding %s.%s", table_name, column_name)
        conn.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_sql}")

    def _safe_json_loads(self, payload_json):
        if payload_json is None:
            return {}
        try:
            parsed = json.loads(str(payload_json))
            return parsed if isinstance(parsed, dict) else {}
        except Exception:
            return {}

    def _deduplicate_sync_queue_sales_events(self, conn):
        duplicates = conn.execute(
            """
            SELECT transaction_id, MIN(id) AS keep_id
            FROM sync_queue
            WHERE entity_type='sales_transaction'
              AND TRIM(COALESCE(transaction_id, '')) <> ''
            GROUP BY transaction_id
            HAVING COUNT(*) > 1
            """
        ).fetchall()

        for tx_id, keep_id in duplicates:
            conn.execute(
                """
                DELETE FROM sync_queue
                WHERE entity_type='sales_transaction'
                  AND transaction_id=?
                  AND id<>?
                """,
                (str(tx_id), int(keep_id)),
            )

    def _backfill_sync_queue_fields(self, conn):
        rows = conn.execute(
            """
            SELECT id, payload_json, COALESCE(sync_event_id, ''), COALESCE(transaction_id, ''),
                   COALESCE(created_at, ''), COALESCE(updated_at, '')
            FROM sync_queue
            """
        ).fetchall()

        for row in rows:
            queue_id = int(row[0])
            payload = self._safe_json_loads(row[1])
            sync_event_id = str(row[2] or "").strip()
            transaction_id = str(row[3] or "").strip()
            created_at = str(row[4] or "").strip() or _utc_now_str()
            updated_at = str(row[5] or "").strip() or created_at

            if not transaction_id:
                transaction_id = str(payload.get("transaction_id") or "").strip()

            if not sync_event_id:
                sync_event_id = str(payload.get("sync_event_id") or "").strip()

            if not sync_event_id:
                sync_event_id = uuid.uuid4().hex

            conn.execute(
                """
                UPDATE sync_queue
                SET sync_event_id=?, transaction_id=?, created_at=?, updated_at=?
                WHERE id=?
                """,
                (sync_event_id, transaction_id, created_at, updated_at, queue_id),
            )

    def _backfill_transactions_from_sales(self, conn):
        rows = conn.execute(
            """
            SELECT
                transaction_id,
                MIN(timestamp) AS ts,
                COALESCE(NULLIF(MAX(payment_method), ''), 'Cash') AS payment_method,
                COALESCE(NULLIF(MAX(seller_pin), ''), '') AS seller_pin,
                COALESCE(NULLIF(MAX(seller_name), ''), 'Unknown') AS seller_name,
                COALESCE(NULLIF(MAX(seller_role), ''), 'Unknown') AS seller_role,
                ROUND(SUM(total_price), 2) AS total_amount,
                COALESCE(NULLIF(MAX(sync_event_id), ''), '') AS sync_event_id
            FROM sales
            WHERE TRIM(COALESCE(transaction_id, '')) <> ''
            GROUP BY transaction_id
            """
        ).fetchall()

        for tx_row in rows:
            tx_id = str(tx_row[0] or "").strip()
            if not tx_id:
                continue

            exists = conn.execute(
                "SELECT 1 FROM transactions WHERE transaction_id=? LIMIT 1", (tx_id,)
            ).fetchone()
            if exists:
                continue

            sync_event_id = str(tx_row[7] or "").strip() or uuid.uuid4().hex
            created_at = str(tx_row[1] or "").strip() or _utc_now_str()

            try:
                conn.execute(
                    """
                    INSERT INTO transactions (
                        transaction_id, sync_event_id, timestamp, payment_method,
                        seller_pin, seller_name, seller_role, total_amount,
                        print_status, print_retry_count, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'printed', 0, ?)
                    """,
                    (
                        tx_id,
                        sync_event_id,
                        created_at,
                        str(tx_row[2] or "Cash"),
                        str(tx_row[3] or ""),
                        str(tx_row[4] or "Unknown"),
                        str(tx_row[5] or "Unknown"),
                        float(tx_row[6] or 0.0),
                        created_at,
                    ),
                )
            except sqlite3.IntegrityError:
                continue

    def seed_data(self, conn):
        self.seed_users(conn)
        count_row = conn.execute("SELECT COUNT(*) FROM products").fetchone()
        if int(count_row[0] if count_row else 0) > 0:
            return

        default_items = [
            ("Apple", 150.00, 100.0),
            ("Banana", 80.00, 50.0),
            ("Orange", 120.00, 100.0),
            ("Mango", 200.00, 50.0),
        ]
        for name, price, stock in default_items:
            conn.execute(
                "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
                (name, float(price), float(stock)),
            )

    def seed_users(self, conn):
        count_row = conn.execute("SELECT COUNT(*) FROM users").fetchone()
        user_count_before_seed = int(count_row[0] if count_row else 0)
        allow_default_seller_inserts = user_count_before_seed == 0

        owner_exists = conn.execute(
            "SELECT 1 FROM users WHERE role='Owner' LIMIT 1"
        ).fetchone()
        if not owner_exists:
            existing_pin = conn.execute(
                "SELECT role FROM users WHERE pin='1234' LIMIT 1"
            ).fetchone()
            if existing_pin and str(existing_pin[0]) != "Owner":
                logger.warning(
                    "Skipping bootstrap owner seed: PIN 1234 belongs to role '%s'.",
                    existing_pin[0],
                )
            else:
                conn.execute(
                    "INSERT OR IGNORE INTO users (pin, role, name) VALUES ('1234', 'Owner', 'Admin')"
                )

        default_sellers = [
            ("0000", "Edrian Patulot"),
            ("1111", "Ace Banaag"),
            ("2222", "Aaron Villaluna"),
        ]
        for pin, default_name in default_sellers:
            existing = conn.execute(
                "SELECT role, name FROM users WHERE pin=? LIMIT 1", (pin,)
            ).fetchone()

            if not existing:
                if allow_default_seller_inserts:
                    conn.execute(
                        "INSERT INTO users (pin, role, name) VALUES (?, 'Seller', ?)",
                        (pin, default_name),
                    )
                continue

            role = str(existing[0] or "")
            clean_name = str(existing[1] or "").strip()
            if role != "Seller":
                logger.info(
                    "Skipping default seller seed for PIN %s because it belongs to role '%s'.",
                    pin,
                    role,
                )
                continue

            if self._is_legacy_seller_name(pin, clean_name):
                conn.execute(
                    "UPDATE users SET name=?, role='Seller' WHERE pin=?",
                    (default_name, pin),
                )

    def _is_legacy_seller_name(self, pin, name):
        clean_name = str(name).strip() if name is not None else ""
        if not clean_name:
            return True
        return pin == "0000" and clean_name.lower() == "staff"

    def _normalize_product_name(self, name):
        return " ".join(str(name or "").strip().split())

    def _normalize_product_key(self, name):
        normalized = self._normalize_product_name(name)
        return normalized.lower()

    def _normalize_payment_method(self, payment_method):
        value = " ".join(str(payment_method or "Cash").strip().split())
        return value or "Cash"

    def _safe_float(self, value, default=0.0):
        try:
            return float(value)
        except (TypeError, ValueError):
            return float(default)

    def _normalize_cart_items(self, cart):
        items = []
        if not isinstance(cart, list):
            return items

        for item in cart:
            if not isinstance(item, dict):
                continue

            name = self._normalize_product_name(item.get("name"))
            if not name:
                continue

            weight = self._safe_float(item.get("weight"), 0.0)
            total_price = self._safe_float(item.get("total"), 0.0)
            if weight <= 0:
                continue
            if total_price < 0:
                continue

            items.append(
                {
                    "name": name,
                    "name_key": name.lower(),
                    "weight": round(weight, 4),
                    "total_price": round(total_price, 2),
                }
            )

        return items

    # --- INVENTORY ---
    def add_product(self, name, price, stock):
        normalized_name = self._normalize_product_name(name)
        normalized_key = self._normalize_product_key(normalized_name)
        normalized_price = self._safe_float(price, -1)
        normalized_stock = self._safe_float(stock, -1)

        if not normalized_name:
            return False
        if normalized_price < 0 or normalized_stock < 0:
            return False

        try:
            with self._transaction() as conn:
                existing = conn.execute(
                    "SELECT 1 FROM products WHERE LOWER(TRIM(name))=? LIMIT 1",
                    (normalized_key,),
                ).fetchone()
                if existing:
                    return False

                conn.execute(
                    "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
                    (normalized_name, normalized_price, normalized_stock),
                )
            return True
        except sqlite3.IntegrityError:
            return False
        except sqlite3.Error as e:
            logger.warning("add_product failed: %s", e)
            return False

    def delete_product(self, name):
        normalized_key = self._normalize_product_key(name)
        with self._transaction() as conn:
            conn.execute(
                "UPDATE products SET deleted = 1 WHERE LOWER(TRIM(name))=?",
                (normalized_key,),
            )
            
            row = conn.execute("SELECT id, price, stock, image_path FROM products WHERE LOWER(TRIM(name))=?", (normalized_key,)).fetchone()
            if row:
                payload = {
                    "entity_type": "product_update",
                    "id": row[0],
                    "name": name,
                    "price": row[1],
                    "stock": row[2],
                    "image_path": row[3],
                    "deleted": 1
                }
                self._enqueue_sync_record_conn(conn, "product_update", payload)

    def update_product(self, name, price, stock):
        normalized_key = self._normalize_product_key(name)
        normalized_price = self._safe_float(price, -1)
        normalized_stock = self._safe_float(stock, -1)

        if normalized_price < 0 or normalized_stock < 0:
            logger.warning(
                "update_product rejected invalid values name=%s price=%s stock=%s",
                name,
                price,
                stock,
            )
            return

        with self._transaction() as conn:
            conn.execute(
                "UPDATE products SET price=?, stock=? WHERE LOWER(TRIM(name))=?",
                (normalized_price, normalized_stock, normalized_key),
            )

    def update_product_price(self, name, price):
        normalized_key = self._normalize_product_key(name)
        normalized_price = self._safe_float(price, -1)
        if normalized_price < 0:
            raise ValueError("Price must be non-negative.")

        with self._connection() as conn:
            local_row = conn.execute(
                "SELECT id FROM products WHERE LOWER(TRIM(name))=? AND deleted=0 LIMIT 1",
                (normalized_key,),
            ).fetchone()
        if not local_row:
            raise ValueError("Product not found.")

        product_id = int(local_row[0])
        cloud_ok, cloud_message = self._update_product_price_in_cloud(
            product_id, normalized_price
        )
        if not cloud_ok:
            raise RuntimeError(cloud_message)

        with self._transaction() as conn:
            result = conn.execute(
                "UPDATE products SET price=? WHERE LOWER(TRIM(name))=? AND deleted=0",
                (normalized_price, normalized_key),
            )
            if result.rowcount != 1:
                raise ValueError("Product not found.")

    def _update_product_price_in_cloud(self, product_id, price):
        supabase_url = str(os.getenv("SUPABASE_URL", "")).strip().rstrip("/")
        supabase_key = str(os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")).strip()
        if not supabase_url or not supabase_key:
            return False, "Missing Supabase configuration. Price was not saved."

        endpoint = (
            f"{supabase_url}/rest/v1/products"
            f"?id=eq.{quote(str(product_id), safe='')}&deleted=eq.false"
        )
        headers = {
            "apikey": supabase_key,
            "Authorization": f"Bearer {supabase_key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }
        payload = json.dumps({"price": price}).encode("utf-8")
        req = urllib.request.Request(endpoint, data=payload, headers=headers, method="PATCH")

        try:
            with urllib.request.urlopen(req, timeout=12) as response:
                response_body = response.read().decode("utf-8", errors="replace")
            updated_rows = json.loads(response_body or "[]")
            if not isinstance(updated_rows, list) or not updated_rows:
                return False, "Cloud product was not updated. Price was not saved."
            return True, ""
        except urllib.error.HTTPError as cloud_error:
            details = cloud_error.read().decode("utf-8", errors="replace")
            logger.error(
                "Supabase product price update failed id=%s status=%s response=%s",
                product_id,
                cloud_error.code,
                details[:500],
            )
            return False, f"Cloud price update failed (HTTP {cloud_error.code})."
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as cloud_error:
            logger.error(
                "Supabase product price update unavailable id=%s: %s",
                product_id,
                cloud_error,
            )
            return False, "Cloud price update unavailable. Price was not saved."

    def get_all_products(self):
        with self._connection() as conn:
            rows = conn.execute(
                """
                SELECT name, price, COALESCE(cloud_stock, stock)
                FROM products
                WHERE deleted = 0
                ORDER BY name COLLATE NOCASE ASC
                """
            ).fetchall()
            return rows

    def get_product_names(self):
        with self._connection() as conn:
            return [
                str(row[0])
                for row in conn.execute(
                    "SELECT name FROM products WHERE deleted=0 ORDER BY name COLLATE NOCASE ASC"
                ).fetchall()
            ]

    def _get_pending_sales_weight(self, conn, product_name):
        norm_target = self._normalize_product_key(product_name)
        rows = conn.execute(
            """
            SELECT payload_json FROM sync_queue
            WHERE status IN ('pending', 'failed') AND entity_type = 'sales_transaction'
            """
        ).fetchall()
        total_pending = 0.0
        for (payload_json,) in rows:
            payload = self._safe_json_loads(payload_json)
            for item in payload.get("items", []):
                item_name = self._normalize_product_key(item.get("product_name"))
                if item_name == norm_target:
                    total_pending += self._safe_float(item.get("weight"), 0.0)
        return total_pending

    def set_cloud_stock(self, product_name, stock):
        normalized_name = self._normalize_product_name(product_name)
        normalized_stock = self._safe_float(stock, -1)
        if not normalized_name or normalized_stock < 0:
            return False

        with self._transaction() as conn:
            pending_weight = self._get_pending_sales_weight(conn, normalized_name)
            effective_stock = max(0.0, normalized_stock - pending_weight)
            result = conn.execute(
                """
                UPDATE products
                SET cloud_stock=?
                WHERE LOWER(TRIM(name))=LOWER(TRIM(?)) AND deleted=0
                """,
                (round(effective_stock, 4), normalized_name),
            )
        return result.rowcount == 1

    def get_sync_state(self, key):
        with self._connection() as conn:
            row = conn.execute(
                "SELECT value FROM sync_state WHERE key=? LIMIT 1", (str(key),)
            ).fetchone()
            return str(row[0]) if row else ""

    def apply_cloud_inventory_adjustment(self, record):
        if not isinstance(record, dict):
            return False

        try:
            adjustment_id = int(record["id"])
            client_id = str(record["client_id"] or "").strip()
            product_name = self._normalize_product_name(record["product_name"])
            quantity = self._safe_float(record["quantity"], 0.0)
            adjustment_type = str(record.get("adjustment_type") or "Adjustment").strip()
            notes = str(record.get("notes") or "").strip()
            timestamp = str(record.get("timestamp") or _utc_now_str()).strip()
        except (KeyError, TypeError, ValueError):
            logger.warning("Ignoring invalid cloud inventory adjustment: %s", record)
            return False

        if adjustment_id <= 0 or not client_id or not product_name or quantity == 0:
            logger.warning("Ignoring incomplete cloud inventory adjustment: %s", record)
            return False

        with self._transaction() as conn:
            seen = conn.execute(
                "SELECT 1 FROM applied_adjustments WHERE client_id=? LIMIT 1",
                (client_id,),
            ).fetchone()
            watermark_row = conn.execute(
                "SELECT value FROM sync_state WHERE key='last_adj_id'"
            ).fetchone()
            watermark = int(watermark_row[0]) if watermark_row else 0

            if seen:
                conn.execute(
                    """
                    INSERT INTO sync_state (key, value) VALUES ('last_adj_id', ?)
                    ON CONFLICT(key) DO UPDATE SET value=excluded.value
                    """,
                    (str(max(watermark, adjustment_id)),),
                )
                return False

            result = conn.execute(
                """
                UPDATE products
                SET stock=stock+?, cloud_stock=COALESCE(cloud_stock, stock)+?
                WHERE LOWER(TRIM(name))=LOWER(TRIM(?))
                  AND stock+? >= 0
                """,
                (quantity, quantity, product_name, quantity),
            )
            if result.rowcount != 1:
                raise ValueError(
                    f"Cannot apply adjustment for {product_name}: product missing or stock would be negative."
                )

            conn.execute(
                """
                INSERT INTO inventory_adjustments
                    (product_name, quantity, adjustment_type, notes, timestamp)
                VALUES (?, ?, ?, ?, ?)
                """,
                (product_name, quantity, adjustment_type, notes, timestamp),
            )
            conn.execute(
                "INSERT INTO applied_adjustments (client_id, applied_at) VALUES (?, ?)",
                (client_id, _utc_now_str()),
            )
            conn.execute(
                """
                INSERT INTO sync_state (key, value) VALUES ('last_adj_id', ?)
                ON CONFLICT(key) DO UPDATE SET value=excluded.value
                """,
                (str(max(watermark, adjustment_id)),),
            )

        logger.info(
            "Applied Supabase inventory adjustment id=%s client_id=%s product=%s quantity=%s",
            adjustment_id,
            client_id,
            product_name,
            quantity,
        )
        return True

    def apply_cloud_product_change(self, record, event_type="UPDATE", old_record=None):
        if not isinstance(record, dict):
            return False

        try:
            product_id = int(record["id"])
            name = self._normalize_product_name(record.get("name"))
            price = self._safe_float(record.get("price"), -1)
            deleted = 1 if bool(record.get("deleted", False)) else 0
        except (KeyError, TypeError, ValueError):
            logger.warning("Ignoring invalid cloud product record: %s", record)
            return False

        if not name or price < 0:
            logger.warning("Ignoring incomplete cloud product record: %s", record)
            return False

        old_name = self._normalize_product_name((old_record or {}).get("name"))
        with self._transaction() as conn:
            local_row = conn.execute(
                "SELECT id FROM products WHERE id=? LIMIT 1", (product_id,)
            ).fetchone()
            if local_row:
                conn.execute(
                    "UPDATE products SET name=?, price=?, deleted=? WHERE id=?",
                    (name, price, deleted, product_id),
                )
            elif old_name:
                result = conn.execute(
                    """
                    UPDATE products
                    SET name=?, price=?, deleted=?
                    WHERE LOWER(TRIM(name))=LOWER(TRIM(?))
                    """,
                    (name, price, deleted, old_name),
                )
                if result.rowcount == 0:
                    conn.execute(
                        """
                        INSERT INTO products (id, name, price, stock, deleted)
                        VALUES (?, ?, ?, 0, ?)
                        """,
                        (product_id, name, price, deleted),
                    )
            else:
                conn.execute(
                    """
                    INSERT INTO products (id, name, price, stock, deleted)
                    VALUES (?, ?, ?, 0, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        name=excluded.name,
                        price=excluded.price,
                        deleted=excluded.deleted
                    """,
                    (product_id, name, price, deleted),
                )

        logger.info(
            "Applied Supabase product %s id=%s name=%s deleted=%s",
            event_type,
            product_id,
            name,
            deleted,
        )
        return True

    def get_product_price(self, name):
        normalized_key = self._normalize_product_key(name)
        with self._connection() as conn:
            row = conn.execute(
                "SELECT price FROM products WHERE LOWER(TRIM(name))=? AND deleted = 0 LIMIT 1",
                (normalized_key,),
            ).fetchone()
            return float(row[0]) if row else 0.0

    def deduct_stock(self, name, weight):
        normalized_key = self._normalize_product_key(name)
        stock_weight = self._safe_float(weight, -1)
        if stock_weight <= 0:
            raise ValueError("Weight must be greater than zero.")

        with self._transaction() as conn:
            result = conn.execute(
                """
                UPDATE products
                SET stock = stock - ?
                WHERE LOWER(TRIM(name))=?
                  AND stock >= ?
                """,
                (stock_weight, normalized_key, stock_weight),
            )
            if result.rowcount != 1:
                raise ValueError("Insufficient stock or product not found.")
                
    @staticmethod
    def format_iso_date(iso_string):
        """Parses a raw ISO-8601 string and returns a clean YYYY-MM-DD HH:MM:SS string."""
        if not iso_string:
            return ""
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(str(iso_string).replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            return str(iso_string).replace("T", " ")[:19]

    def record_inventory_adjustment(self, product_name, quantity, adjustment_type, notes=""):
        amount = abs(self._safe_float(quantity, 0.0))
        if str(adjustment_type or "").strip().lower() == "restock":
            amount = amount
        else:
            amount = -amount
        return self.record_signed_inventory_adjustment(
            product_name,
            amount,
            adjustment_type,
            notes,
        )

    def record_signed_inventory_adjustment(self, product_name, quantity, adjustment_type, notes=""):
        normalized_key = self._normalize_product_key(product_name)
        signed_quantity = self._safe_float(quantity, 0.0)
        if signed_quantity == 0:
            return False, "Weight must be greater than zero."
            
        timestamp = _utc_now_str()
        client_id = str(uuid.uuid4())
        
        try:
            with self._transaction() as conn:
                # 1. Apply the signed adjustment atomically.
                result = conn.execute(
                    """
                    UPDATE products
                    SET stock = stock + ?
                    WHERE LOWER(TRIM(name))=?
                      AND stock + ? >= 0
                    """,
                    (signed_quantity, normalized_key, signed_quantity),
                )
                if result.rowcount != 1:
                    raise ValueError("Insufficient stock or product not found.")
                    
                # 2. Insert the transaction details into the local table
                conn.execute(
                    """
                    INSERT INTO inventory_adjustments
                        (product_name, quantity, adjustment_type, notes, timestamp, client_id)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (product_name, signed_quantity, adjustment_type, notes, timestamp, client_id),
                )
                conn.execute(
                    "INSERT OR IGNORE INTO applied_adjustments (client_id, applied_at) VALUES (?, ?)",
                    (client_id, _utc_now_str()),
                )
        except Exception as e:
            logger.error(f"Failed to record local inventory adjustment: {e}")
            return False, str(e)

        pushed, push_error = self._push_adjustment_to_cloud(
            product_name,
            signed_quantity,
            adjustment_type,
            notes,
            timestamp,
            client_id,
        )
        if not pushed:
            logger.warning(
                "Local inventory adjustment saved but cloud sync failed client_id=%s error=%s",
                client_id,
                push_error,
            )
            return True, "Adjustment recorded locally. Cloud sync pending."

        return True, "Adjustment recorded and synced to Cloud."

    def get_all_inventory_adjustments(self):
        with self._connection() as conn:
            return conn.execute(
                """
                SELECT product_name, quantity, adjustment_type, notes, timestamp 
                FROM inventory_adjustments 
                ORDER BY timestamp DESC
                """
            ).fetchall()

    def push_all_adjustments(self):
        try:
            import urllib.request, json
            supabase_url = str(os.getenv("SUPABASE_URL", "")).strip().rstrip("/")
            supabase_key = str(os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")).strip()
            
            if not supabase_url or not supabase_key:
                return False, "Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY in environment."

            endpoint = f"{supabase_url}/rest/v1/inventory_adjustments"
            headers = {
                "apikey": supabase_key,
                "Authorization": f"Bearer {supabase_key}",
                "Content-Type": "application/json",
                "Prefer": "resolution=merge-duplicates"
            }
            
            # Step 1: Clear Supabase
            try:
                del_req = urllib.request.Request(f"{endpoint}?product_name=not.is.null", headers=headers, method="DELETE")
                with urllib.request.urlopen(del_req, timeout=12) as response:
                    response.read()
            except urllib.error.HTTPError as e:
                err_body = e.read().decode('utf-8', errors='replace')
                logger.error("Supabase DELETE HTTP Error: %s", err_body)
                return False, f"Supabase Delete Error: {err_body}"

            # Step 2: Push all local adjustments
            with self._connection() as conn:
                local_adj = conn.execute("SELECT product_name, quantity, adjustment_type, notes, timestamp FROM inventory_adjustments").fetchall()
                
            payload_list = [
                {
                    "product_name": p[0],
                    "quantity": float(p[1]),
                    "adjustment_type": p[2],
                    "notes": p[3],
                    "timestamp": p[4]
                }
                for p in local_adj
            ]
            if payload_list:
                payload_bytes = json.dumps(payload_list).encode('utf-8')
                req = urllib.request.Request(endpoint, data=payload_bytes, headers=headers, method="POST")
                try:
                    with urllib.request.urlopen(req, timeout=12) as response:
                        response.read() # Read response to ensure completion
                except urllib.error.HTTPError as e:
                    err_body = e.read().decode('utf-8', errors='replace')
                    logger.error("Supabase POST HTTP Error: %s", err_body)
                    return False, f"Supabase POST Error: {err_body}"
                    
            return True, "Local adjustments successfully pushed to Cloud."
        except Exception as e:
            logger.error("push_all_adjustments Exception: %s", str(e))
            return False, str(e)

    def pull_all_adjustments(self):
        try:
            import urllib.request, json
            supabase_url = str(os.getenv("SUPABASE_URL", "")).strip().rstrip("/")
            supabase_key = str(os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")).strip()
            
            if not supabase_url or not supabase_key:
                return False, "Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY."

            endpoint = f"{supabase_url}/rest/v1/inventory_adjustments?select=*"
            headers = {
                "apikey": supabase_key,
                "Authorization": f"Bearer {supabase_key}"
            }
            
            req = urllib.request.Request(endpoint, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as response:
                cloud_data = json.loads(response.read().decode('utf-8'))
                
            if not cloud_data:
                with self._transaction() as conn:
                    conn.execute("DELETE FROM inventory_adjustments")
                return True, "Cloud database is empty. Local database cleared."

            pulled_count = 0
            with self._transaction() as conn:
                conn.execute("DELETE FROM inventory_adjustments")
                
                for row in cloud_data:
                    p_name = row.get("product_name")
                    qty = float(row.get("quantity", 0))
                    adj_type = row.get("adjustment_type")
                    notes = row.get("notes")
                    tstamp = self.format_iso_date(row.get("timestamp"))
                    
                    conn.execute(
                        "INSERT INTO inventory_adjustments (product_name, quantity, adjustment_type, notes, timestamp) VALUES (?, ?, ?, ?, ?)",
                        (p_name, qty, adj_type, notes, tstamp)
                    )
                    pulled_count += 1
                    
            return True, f"Successfully pulled {pulled_count} new adjustments."
        except Exception as e:
            return False, str(e)

    # --- CLOUD SYNC QUEUE ---

    # --- TRANSACTIONS, PRINT, SYNC ---
    def _build_sync_payload(
        self,
        timestamp,
        transaction_id,
        payment_method,
        seller_pin,
        seller_name,
        seller_role,
        sync_event_id,
        items,
    ):
        return {
            "timestamp": timestamp,
            "transaction_id": str(transaction_id or ""),
            "payment_method": str(payment_method or "Cash"),
            "sync_event_id": str(sync_event_id or ""),
            "seller": {
                "pin": str(seller_pin or ""),
                "name": str(seller_name or "Unknown"),
                "role": str(seller_role or "Unknown"),
            },
            "items": [
                {
                    "product_name": str(item["product_name"]),
                    "weight": round(float(item["weight"]), 4),
                    "total_price": round(float(item["total_price"]), 2),
                }
                for item in items
            ],
        }

    def _enqueue_sync_record_conn(
        self,
        conn,
        entity_type,
        payload,
        sync_event_id=None,
        transaction_id=None,
    ):
        payload_json = json.dumps(payload, ensure_ascii=True, separators=(",", ":"))
        now = _utc_now_str()

        safe_entity_type = str(entity_type or "generic").strip() or "generic"
        safe_sync_event_id = str(sync_event_id or payload.get("sync_event_id") or "").strip()
        safe_tx_id = str(transaction_id or payload.get("transaction_id") or "").strip()

        if not safe_sync_event_id:
            safe_sync_event_id = uuid.uuid4().hex

        try:
            result = conn.execute(
                """
                INSERT INTO sync_queue (
                    sync_event_id, transaction_id, entity_type, payload_json,
                    status, retry_count, next_attempt_at, last_error,
                    created_at, updated_at, synced_at
                )
                VALUES (?, ?, ?, ?, 'pending', 0, ?, NULL, ?, ?, NULL)
                """,
                (
                    safe_sync_event_id,
                    safe_tx_id,
                    safe_entity_type,
                    payload_json,
                    now,
                    now,
                    now,
                ),
            )
            return int(result.lastrowid)
        except sqlite3.IntegrityError:
            row = conn.execute(
                "SELECT id FROM sync_queue WHERE sync_event_id=? LIMIT 1",
                (safe_sync_event_id,),
            ).fetchone()
            if row:
                return int(row[0])

            if safe_entity_type == "sales_transaction" and safe_tx_id:
                row = conn.execute(
                    """
                    SELECT id
                    FROM sync_queue
                    WHERE entity_type='sales_transaction'
                      AND transaction_id=?
                    LIMIT 1
                    """,
                    (safe_tx_id,),
                ).fetchone()
                if row:
                    return int(row[0])

            raise

    def enqueue_sync_record(
        self,
        entity_type,
        payload,
        commit=True,
        sync_event_id=None,
        transaction_id=None,
        conn=None,
    ):
        if not isinstance(payload, dict):
            raise ValueError("Sync payload must be a JSON object.")

        if conn is not None:
            return self._enqueue_sync_record_conn(
                conn,
                entity_type,
                payload,
                sync_event_id=sync_event_id,
                transaction_id=transaction_id,
            )

        with self._transaction() as tx_conn:
            return self._enqueue_sync_record_conn(
                tx_conn,
                entity_type,
                payload,
                sync_event_id=sync_event_id,
                transaction_id=transaction_id,
            )

    def create_checkout_transaction(
        self,
        cart,
        payment_method,
        transaction_id,
        user_info=None,
        total_amount=None,
        tendered=None,
        create_print_job=True,
    ):
        normalized_items = self._normalize_cart_items(cart)
        if not normalized_items:
            raise ValueError("Cart is empty or contains invalid items.")

        safe_tx_id = str(transaction_id or "").strip()
        if not safe_tx_id:
            raise ValueError("Transaction ID is required.")

        safe_payment_method = self._normalize_payment_method(payment_method)
        user_info = user_info or {}
        seller_pin = str(user_info.get("pin") or "").strip()
        seller_name = str(user_info.get("name") or "Unknown").strip() or "Unknown"
        seller_role = str(user_info.get("role") or "Unknown").strip() or "Unknown"
        sync_event_id = uuid.uuid4().hex
        created_at = _utc_now_str()

        computed_items = []
        computed_total = 0.0

        with self._transaction() as conn:
            existing = conn.execute(
                "SELECT 1 FROM transactions WHERE transaction_id=? LIMIT 1",
                (safe_tx_id,),
            ).fetchone()
            if existing:
                raise ValueError("Transaction already exists.")

            for item in normalized_items:
                product_row = conn.execute(
                    """
                    SELECT name, price, stock, cloud_stock
                    FROM products
                    WHERE LOWER(TRIM(name))=? AND deleted = 0
                    LIMIT 1
                    """,
                    (item["name_key"],),
                ).fetchone()

                if not product_row:
                    raise ValueError(f"Product not found: {item['name']}")

                canonical_name = str(product_row[0])
                unit_price = self._safe_float(product_row[1], -1)
                local_stock = self._safe_float(product_row[2], 0.0)
                raw_cloud_stock = product_row[3]
                has_cloud_stock = raw_cloud_stock is not None
                cloud_stock_val = self._safe_float(raw_cloud_stock, 0.0) if has_cloud_stock else 0.0
                # Use cloud computed stock when available; fall back to local stock.
                available_stock = cloud_stock_val if has_cloud_stock else local_stock
                line_weight = self._safe_float(item["weight"], 0.0)

                if unit_price < 0:
                    raise ValueError(f"Invalid product price for {canonical_name}.")
                if line_weight <= 0:
                    raise ValueError(f"Invalid weight for {canonical_name}.")
                if available_stock < line_weight:
                    raise ValueError(f"Insufficient stock for {canonical_name}.")

                expected_total = round(unit_price * line_weight, 2)
                provided_total = self._safe_float(item["total_price"], expected_total)
                if abs(provided_total - expected_total) > 0.05:
                    logger.warning(
                        "Transaction line total adjusted product=%s tx=%s provided=%.2f expected=%.2f",
                        canonical_name,
                        safe_tx_id,
                        provided_total,
                        expected_total,
                    )
                line_total = expected_total

                if has_cloud_stock:
                    # Deduct from cloud_stock (authoritative). Keep local stock
                    # non-negative by clamping it to MAX(0, stock - weight).
                    update_result = conn.execute(
                        """
                        UPDATE products
                        SET cloud_stock = cloud_stock - ?,
                            stock = MAX(0, stock - ?)
                        WHERE LOWER(TRIM(name))=?
                          AND cloud_stock >= ?
                        """,
                        (line_weight, line_weight, item["name_key"], line_weight),
                    )
                else:
                    update_result = conn.execute(
                        """
                        UPDATE products
                        SET stock = stock - ?
                        WHERE LOWER(TRIM(name))=?
                          AND stock >= ?
                        """,
                        (line_weight, item["name_key"], line_weight),
                    )
                if update_result.rowcount != 1:
                    raise ValueError(f"Insufficient stock for {canonical_name}.")

                conn.execute(
                    """
                    INSERT INTO sales (
                        timestamp, transaction_id, sync_event_id, product_name,
                        weight, total_price, payment_method, seller_pin,
                        seller_name, seller_role
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        created_at,
                        safe_tx_id,
                        sync_event_id,
                        canonical_name,
                        round(line_weight, 4),
                        line_total,
                        safe_payment_method,
                        seller_pin,
                        seller_name,
                        seller_role,
                    ),
                )

                computed_items.append(
                    {
                        "product_name": canonical_name,
                        "weight": round(line_weight, 4),
                        "total_price": line_total,
                    }
                )
                computed_total = round(computed_total + line_total, 2)

            safe_total = computed_total if total_amount is None else self._safe_float(total_amount, computed_total)
            if safe_total < 0:
                raise ValueError("Invalid transaction total.")
            if abs(safe_total - computed_total) > 0.05:
                logger.warning(
                    "Transaction total adjusted tx=%s provided=%.2f expected=%.2f",
                    safe_tx_id,
                    safe_total,
                    computed_total,
                )
                safe_total = computed_total

            conn.execute(
                """
                INSERT INTO transactions (
                    transaction_id, sync_event_id, timestamp, payment_method,
                    seller_pin, seller_name, seller_role, total_amount,
                    print_status, print_retry_count, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                """,
                (
                    safe_tx_id,
                    sync_event_id,
                    created_at,
                    safe_payment_method,
                    seller_pin,
                    seller_name,
                    seller_role,
                    round(safe_total, 2),
                    "pending" if create_print_job else "printed",
                    created_at,
                ),
            )

            sync_payload = self._build_sync_payload(
                created_at,
                safe_tx_id,
                safe_payment_method,
                seller_pin,
                seller_name,
                seller_role,
                sync_event_id,
                computed_items,
            )

            queue_id = self._enqueue_sync_record_conn(
                conn,
                "sales_transaction",
                sync_payload,
                sync_event_id=sync_event_id,
                transaction_id=safe_tx_id,
            )

            if create_print_job:
                print_payload = {
                    "cart": [
                        {
                            "name": item["product_name"],
                            "weight": item["weight"],
                            "total": item["total_price"],
                        }
                        for item in computed_items
                    ],
                    "grand_total": round(safe_total, 2),
                    "tendered": None if tendered is None else round(self._safe_float(tendered, 0.0), 2),
                    "payment_method": safe_payment_method,
                    "transaction_id": safe_tx_id,
                    "seller_name": seller_name,
                }
                conn.execute(
                    """
                    INSERT INTO print_jobs (
                        transaction_id, payload_json, status, retry_count,
                        next_attempt_at, last_error, created_at, updated_at, printed_at
                    )
                    VALUES (?, ?, 'pending', 0, ?, NULL, ?, ?, NULL)
                    """,
                    (
                        safe_tx_id,
                        json.dumps(print_payload, ensure_ascii=True, separators=(",", ":")),
                        created_at,
                        created_at,
                        created_at,
                    ),
                )

        return {
            "transaction_id": safe_tx_id,
            "sync_event_id": sync_event_id,
            "queue_id": int(queue_id),
            "total_amount": round(computed_total, 2),
            "items": computed_items,
            "print_status": "pending" if create_print_job else "printed",
        }

    def save_transaction(self, cart, payment_method, transaction_id, user_info=None):
        return self.create_checkout_transaction(
            cart,
            payment_method,
            transaction_id,
            user_info=user_info,
            total_amount=None,
            tendered=None,
            create_print_job=False,
        )

    def get_print_job(self, transaction_id):
        tx_id = str(transaction_id or "").strip()
        if not tx_id:
            return None

        with self._connection() as conn:
            row = conn.execute(
                """
                SELECT id, transaction_id, payload_json, status, retry_count,
                       next_attempt_at, last_error, created_at, updated_at, printed_at
                FROM print_jobs
                WHERE transaction_id=?
                LIMIT 1
                """,
                (tx_id,),
            ).fetchone()

        if not row:
            return None

        return {
            "id": int(row[0]),
            "transaction_id": str(row[1]),
            "payload": self._safe_json_loads(row[2]),
            "status": str(row[3] or "pending"),
            "retry_count": int(row[4] or 0),
            "next_attempt_at": row[5],
            "last_error": row[6],
            "created_at": row[7],
            "updated_at": row[8],
            "printed_at": row[9],
        }

    def get_due_print_jobs(self, limit=10, max_retries=5):
        safe_limit = max(1, int(limit or 10))
        safe_max_retries = max(1, int(max_retries or 5))
        now = _utc_now_str()

        with self._connection() as conn:
            rows = conn.execute(
                """
                SELECT id, transaction_id, payload_json, status, retry_count,
                       next_attempt_at, last_error
                FROM print_jobs
                WHERE status IN ('pending', 'failed')
                  AND retry_count < ?
                  AND (next_attempt_at IS NULL OR next_attempt_at <= ?)
                ORDER BY id ASC
                LIMIT ?
                """,
                (safe_max_retries, now, safe_limit),
            ).fetchall()

        jobs = []
        for row in rows:
            jobs.append(
                {
                    "id": int(row[0]),
                    "transaction_id": str(row[1]),
                    "payload": self._safe_json_loads(row[2]),
                    "status": str(row[3] or "pending"),
                    "retry_count": int(row[4] or 0),
                    "next_attempt_at": row[5],
                    "last_error": row[6],
                }
            )
        return jobs

    def mark_print_job_printed(self, transaction_id):
        tx_id = str(transaction_id or "").strip()
        if not tx_id:
            return False

        now = _utc_now_str()
        with self._transaction() as conn:
            result = conn.execute(
                """
                UPDATE print_jobs
                SET status='printed', retry_count=retry_count,
                    last_error=NULL, updated_at=?, printed_at=?, next_attempt_at=NULL
                WHERE transaction_id=?
                """,
                (now, now, tx_id),
            )
            conn.execute(
                """
                UPDATE transactions
                SET print_status='printed', last_print_error=NULL,
                    last_print_attempt_at=?, print_retry_count=0
                WHERE transaction_id=?
                """,
                (now, tx_id),
            )
            return result.rowcount == 1

    def mark_print_job_failed(
        self,
        transaction_id,
        error_message,
        retry_count,
        next_attempt_at,
        permanent=False,
    ):
        tx_id = str(transaction_id or "").strip()
        if not tx_id:
            return False

        now = _utc_now_str()
        safe_status = "failed" if not permanent else "failed"
        safe_error = str(error_message or "")[:500]

        with self._transaction() as conn:
            result = conn.execute(
                """
                UPDATE print_jobs
                SET status=?, retry_count=?, last_error=?,
                    next_attempt_at=?, updated_at=?
                WHERE transaction_id=?
                """,
                (safe_status, int(retry_count), safe_error, next_attempt_at, now, tx_id),
            )
            conn.execute(
                """
                UPDATE transactions
                SET print_status='failed', print_retry_count=?,
                    last_print_error=?, last_print_attempt_at=?
                WHERE transaction_id=?
                """,
                (int(retry_count), safe_error, now, tx_id),
            )
            return result.rowcount == 1

    def get_sync_queue_status(self):
        with self._connection() as conn:
            row = conn.execute(
                """
                SELECT
                    SUM(CASE WHEN status='pending' THEN 1 ELSE 0 END) AS pending_count,
                    SUM(CASE WHEN status='failed' THEN 1 ELSE 0 END) AS failed_count,
                    SUM(CASE WHEN status='permanent_failed' THEN 1 ELSE 0 END) AS permanent_failed_count,
                    SUM(CASE WHEN status='synced' THEN 1 ELSE 0 END) AS synced_count,
                    MAX(synced_at) AS last_synced_at
                FROM sync_queue
                """
            ).fetchone() or (0, 0, 0, 0, None)

        return {
            "pending_count": int(row[0] or 0),
            "failed_count": int(row[1] or 0),
            "permanent_failed_count": int(row[2] or 0),
            "synced_count": int(row[3] or 0),
            "last_synced_at": row[4],
        }

    def get_failed_sync_items(self, limit=100, include_permanent=True):
        safe_limit = max(1, int(limit or 100))
        statuses = ["failed"]
        if include_permanent:
            statuses.append("permanent_failed")

        placeholder = ",".join("?" for _ in statuses)
        query = f"""
            SELECT
                id, status, retry_count, next_attempt_at, last_error,
                entity_type, transaction_id, sync_event_id, updated_at, created_at
            FROM sync_queue
            WHERE status IN ({placeholder})
            ORDER BY id DESC
            LIMIT ?
        """

        with self._connection() as conn:
            rows = conn.execute(query, (*statuses, safe_limit)).fetchall()

        result = []
        for row in rows:
            result.append(
                {
                    "id": int(row[0]),
                    "status": str(row[1] or ""),
                    "retry_count": int(row[2] or 0),
                    "next_attempt_at": row[3],
                    "last_error": row[4],
                    "entity_type": str(row[5] or ""),
                    "transaction_id": str(row[6] or ""),
                    "sync_event_id": str(row[7] or ""),
                    "updated_at": row[8],
                    "created_at": row[9],
                }
            )
        return result

    def _retry_sync_rows(self, statuses, queue_id=None, limit=100):
        allowed = {"failed", "permanent_failed"}
        safe_statuses = [status for status in statuses if status in allowed]
        if not safe_statuses:
            return 0

        safe_limit = max(1, int(limit or 100))
        now = _utc_now_str()
        placeholder = ",".join("?" for _ in safe_statuses)

        with self._transaction() as conn:
            if queue_id is not None:
                query = f"""
                    UPDATE sync_queue
                    SET status='pending', retry_count=0, next_attempt_at=?,
                        last_error=NULL, updated_at=?
                    WHERE id=? AND status IN ({placeholder})
                """
                params = [now, now, int(queue_id), *safe_statuses]
                result = conn.execute(query, tuple(params))
                return int(result.rowcount)

            query = f"""
                UPDATE sync_queue
                SET status='pending', retry_count=0, next_attempt_at=?,
                    last_error=NULL, updated_at=?
                WHERE id IN (
                    SELECT id
                    FROM sync_queue
                    WHERE status IN ({placeholder})
                    ORDER BY id ASC
                    LIMIT ?
                )
            """
            params = [now, now, *safe_statuses, safe_limit]
            result = conn.execute(query, tuple(params))
            return int(result.rowcount)

    def retry_failed_sync(self, queue_id=None, limit=100, include_permanent=True):
        statuses = ["failed"]
        if include_permanent:
            statuses.append("permanent_failed")
        return self._retry_sync_rows(statuses, queue_id=queue_id, limit=limit)

    def retry_permanently_failed_sync(self, queue_id=None, limit=100):
        return self._retry_sync_rows(["permanent_failed"], queue_id=queue_id, limit=limit)

    def backfill_sales_to_sync_queue(self, limit=None):
        with self._transaction() as conn:
            existing_tx_ids = set()
            existing_rows = conn.execute(
                """
                SELECT transaction_id, payload_json
                FROM sync_queue
                WHERE entity_type='sales_transaction'
                """
            ).fetchall()
            for row in existing_rows:
                tx_id = str(row[0] or "").strip()
                if not tx_id:
                    payload = self._safe_json_loads(row[1])
                    tx_id = str(payload.get("transaction_id") or "").strip()
                if tx_id:
                    existing_tx_ids.add(tx_id)

            query = """
                SELECT
                    transaction_id,
                    MIN(timestamp) AS ts,
                    COALESCE(NULLIF(MAX(payment_method), ''), 'Cash') AS payment_method,
                    COALESCE(NULLIF(MAX(seller_pin), ''), '') AS seller_pin,
                    COALESCE(NULLIF(MAX(seller_name), ''), 'Unknown') AS seller_name,
                    COALESCE(NULLIF(MAX(seller_role), ''), 'Unknown') AS seller_role,
                    ROUND(SUM(total_price), 2) AS total_amount,
                    COALESCE(NULLIF(MAX(sync_event_id), ''), '') AS sync_event_id
                FROM sales
                WHERE TRIM(COALESCE(transaction_id, '')) <> ''
                GROUP BY transaction_id
                ORDER BY MIN(timestamp) ASC
            """
            params = []
            if limit is not None:
                query += " LIMIT ?"
                params.append(max(1, int(limit)))

            tx_rows = conn.execute(query, tuple(params)).fetchall()
            queued_count = 0

            for tx_row in tx_rows:
                tx_id = str(tx_row[0] or "").strip()
                if not tx_id or tx_id in existing_tx_ids:
                    continue

                item_rows = conn.execute(
                    """
                    SELECT product_name, weight, total_price
                    FROM sales
                    WHERE transaction_id=?
                    ORDER BY id ASC
                    """,
                    (tx_id,),
                ).fetchall()
                if not item_rows:
                    continue

                items = []
                for product_name, weight, total_price in item_rows:
                    items.append(
                        {
                            "product_name": str(product_name or ""),
                            "weight": round(self._safe_float(weight, 0.0), 4),
                            "total_price": round(self._safe_float(total_price, 0.0), 2),
                        }
                    )

                sync_event_id = str(tx_row[7] or "").strip() or uuid.uuid4().hex
                payload = self._build_sync_payload(
                    str(tx_row[1] or _utc_now_str()),
                    tx_id,
                    str(tx_row[2] or "Cash"),
                    str(tx_row[3] or ""),
                    str(tx_row[4] or "Unknown"),
                    str(tx_row[5] or "Unknown"),
                    sync_event_id,
                    items,
                )

                try:
                    self._enqueue_sync_record_conn(
                        conn,
                        "sales_transaction",
                        payload,
                        sync_event_id=sync_event_id,
                        transaction_id=tx_id,
                    )
                    queued_count += 1
                    existing_tx_ids.add(tx_id)
                except sqlite3.IntegrityError:
                    continue

            return queued_count

    # --- REPORTS / HISTORY ---
    def get_fastest_moving_items(self):
        with self._connection() as conn:
            rows = conn.execute(
                """
                SELECT
                    p.name AS product_name,
                    SUM(s.weight) AS total_vol,
                    COUNT(*) AS freq
                FROM sales s
                INNER JOIN products p
                    ON LOWER(TRIM(p.name)) = LOWER(TRIM(s.product_name))
                GROUP BY p.name
                ORDER BY total_vol DESC
                LIMIT 5
                """
            ).fetchall()
            return rows

    def get_daily_sales_summary(self):
        with self._connection() as conn:
            rows = conn.execute(
                """
                SELECT date(timestamp) as sale_date,
                       COUNT(DISTINCT transaction_id) as num_transactions,
                       ROUND(SUM(total_price), 2) as revenue
                FROM sales
                GROUP BY sale_date
                ORDER BY sale_date DESC
                LIMIT 30
                """
            ).fetchall()
            return rows

    def get_history_grouped(self, start_date=None, end_date=None):
        query = (
            "SELECT "
            "MIN(timestamp), "
            "transaction_id, "
            "COUNT(product_name), "
            "ROUND(SUM(total_price), 2), "
            "COALESCE(NULLIF(MAX(seller_name), ''), 'Unknown') || ' (' || "
            "COALESCE(NULLIF(MAX(seller_role), ''), 'Unknown') || ')' AS seller, "
            "MAX(payment_method) "
            "FROM sales"
        )

        params = []
        where_clauses = []
        
        if start_date:
            where_clauses.append("date(timestamp) >= date(?)")
            params.append(start_date)
        if end_date:
            where_clauses.append("date(timestamp) <= date(?)")
            params.append(end_date)
            
        if where_clauses:
            query += " WHERE " + " AND ".join(where_clauses)

        query += " GROUP BY transaction_id ORDER BY MIN(timestamp) DESC"

        with self._connection() as conn:
            rows = conn.execute(query, tuple(params)).fetchall()
            return rows

    def get_transaction_details(self, transaction_id):
        tx_id = str(transaction_id or "").strip()
        with self._connection() as conn:
            rows = conn.execute(
                """
                SELECT product_name, weight, total_price
                FROM sales
                WHERE transaction_id=?
                ORDER BY id ASC
                """,
                (tx_id,),
            ).fetchall()
            return rows

    # --- USERS ---
    def get_user_by_pin(self, pin):
        safe_pin = str(pin).strip()
        with self._connection() as conn:
            row = conn.execute(
                "SELECT pin, role, name FROM users WHERE pin=? LIMIT 1",
                (safe_pin,),
            ).fetchone()

        if not row:
            return None
        return {"pin": str(row[0]), "role": str(row[1]), "name": str(row[2])}

    def _is_valid_pin(self, pin):
        safe_pin = str(pin).strip()
        return len(safe_pin) == 4 and safe_pin.isdigit()

    def _normalize_seller_name(self, name):
        return str(name).strip().lower() if name is not None else ""

    def _get_seller_name_matches_with_conn(self, conn, name):
        normalized_name = self._normalize_seller_name(name)
        if not normalized_name:
            return []

        rows = conn.execute(
            """
            SELECT pin, name
            FROM users
            WHERE role='Seller'
              AND LOWER(TRIM(COALESCE(name, ''))) = ?
            ORDER BY pin ASC
            """,
            (normalized_name,),
        ).fetchall()
        return [{"pin": str(row[0]), "name": str(row[1] or "")} for row in rows]

    def _get_seller_name_matches(self, name):
        with self._connection() as conn:
            return self._get_seller_name_matches_with_conn(conn, name)

    def get_seller_accounts(self):
        with self._connection() as conn:
            rows = conn.execute(
                """
                SELECT pin, name
                FROM users
                WHERE role='Seller'
                ORDER BY name COLLATE NOCASE ASC, pin ASC
                """
            ).fetchall()
            return rows

    def upsert_seller_account(self, pin, name):
        pin = str(pin).strip()
        name = str(name).strip() if name is not None else ""

        if not self._is_valid_pin(pin):
            return False, "PIN must be a 4-digit number."
        if not name:
            return False, "Name cannot be empty."

        try:
            with self._transaction() as conn:
                existing_pin_account = conn.execute(
                    "SELECT role FROM users WHERE pin=?",
                    (pin,),
                ).fetchone()

                existing_name_matches = self._get_seller_name_matches_with_conn(conn, name)
                if len(existing_name_matches) > 1:
                    return False, "Duplicate seller names exist. Select a seller and use Update Seller."
                existing_name_account = existing_name_matches[0] if existing_name_matches else None

                if existing_pin_account and str(existing_pin_account[0]) != "Seller":
                    return False, "PIN belongs to a non-seller account."

                if existing_name_account and existing_name_account["pin"] != pin:
                    if existing_pin_account:
                        return False, "PIN is already in use by another seller account."
                    result = conn.execute(
                        "UPDATE users SET pin=?, name=?, role='Seller' WHERE pin=? AND role='Seller'",
                        (pin, name, existing_name_account["pin"]),
                    )
                    if result.rowcount != 1:
                        return False, "Seller account not found."
                    message = "Seller account updated successfully."
                elif existing_pin_account:
                    conn.execute(
                        "UPDATE users SET name=?, role='Seller' WHERE pin=?",
                        (name, pin),
                    )
                    message = "Seller account updated successfully."
                else:
                    conn.execute(
                        "INSERT INTO users (pin, role, name) VALUES (?, 'Seller', ?)",
                        (pin, name),
                    )
                    message = "Seller account added successfully."

            return True, message
        except sqlite3.IntegrityError:
            return False, "PIN is already in use by another account."
        except sqlite3.Error as e:
            logger.warning("upsert_seller_account failed: %s", e)
            return False, "Failed to save seller account."

    def update_seller_account(self, current_pin, new_pin, new_name):
        current_pin = str(current_pin).strip()
        new_pin = str(new_pin).strip()
        new_name = str(new_name).strip() if new_name is not None else ""

        if not self._is_valid_pin(current_pin):
            return False, "Select a valid seller account to update."
        if not self._is_valid_pin(new_pin):
            return False, "PIN must be a 4-digit number."
        if not new_name:
            return False, "Name cannot be empty."

        try:
            with self._transaction() as conn:
                current_account = conn.execute(
                    "SELECT role, name FROM users WHERE pin=?",
                    (current_pin,),
                ).fetchone()
                if not current_account:
                    return False, "Seller account not found."
                if str(current_account[0]) != "Seller":
                    return False, "Only seller accounts can be updated."

                pin_conflict = conn.execute(
                    "SELECT role FROM users WHERE pin=?",
                    (new_pin,),
                ).fetchone()
                if pin_conflict and new_pin != current_pin:
                    if str(pin_conflict[0]) != "Seller":
                        return False, "PIN belongs to a non-seller account."
                    return False, "PIN is already in use by another seller account."

                existing_name_matches = self._get_seller_name_matches_with_conn(conn, new_name)
                if len(existing_name_matches) > 1:
                    return False, "Duplicate seller names exist. Resolve duplicates before updating."
                existing_name_account = existing_name_matches[0] if existing_name_matches else None
                if existing_name_account and existing_name_account["pin"] != current_pin:
                    return False, "Seller name already exists. Select that seller and use Update Seller."

                current_name = str(current_account[1]).strip() if current_account[1] is not None else ""
                if current_pin == new_pin and current_name == new_name:
                    return True, "Seller account is unchanged."

                result = conn.execute(
                    "UPDATE users SET pin=?, name=?, role='Seller' WHERE pin=? AND role='Seller'",
                    (new_pin, new_name, current_pin),
                )
                if result.rowcount != 1:
                    return False, "Seller account not found."

            return True, "Seller account updated successfully."
        except sqlite3.IntegrityError:
            return False, "PIN is already in use by another account."
        except sqlite3.Error as e:
            logger.warning("update_seller_account failed: %s", e)
            return False, "Failed to update seller account."

    def delete_seller_account(self, pin):
        pin = str(pin).strip()

        if not self._is_valid_pin(pin):
            return False, "PIN must be a 4-digit number."

        try:
            with self._transaction() as conn:
                existing = conn.execute(
                    "SELECT role FROM users WHERE pin=?",
                    (pin,),
                ).fetchone()
                if not existing:
                    return False, "Seller account not found."
                if str(existing[0]) != "Seller":
                    return False, "Only seller accounts can be deleted."

                result = conn.execute(
                    "DELETE FROM users WHERE pin=? AND role='Seller'",
                    (pin,),
                )
                if result.rowcount != 1:
                    return False, "Seller account not found."

            return True, "Seller account deleted successfully."
        except sqlite3.Error as e:
            logger.warning("delete_seller_account failed: %s", e)
            return False, "Failed to delete seller account."

    def verify_admin_pin(self, pin):
        pin = str(pin).strip()
        with self._connection() as conn:
            row = conn.execute(
                "SELECT 1 FROM users WHERE pin=? AND role='Owner' LIMIT 1",
                (pin,),
            ).fetchone()
            return row is not None

    def change_admin_pin(self, current_pin, new_pin, confirm_pin=None):
        current_pin = str(current_pin).strip()
        new_pin = str(new_pin).strip()
        confirm_pin = str(confirm_pin).strip() if confirm_pin is not None else None

        if not self.verify_admin_pin(current_pin):
            return False, "Current admin PIN is incorrect."
        if not self._is_valid_pin(new_pin):
            return False, "New PIN must be a 4-digit number."
        if confirm_pin is not None and new_pin != confirm_pin:
            return False, "New PIN and confirmation PIN do not match."

        try:
            with self._transaction() as conn:
                conflict = conn.execute(
                    "SELECT role FROM users WHERE pin=?",
                    (new_pin,),
                ).fetchone()
                if conflict and new_pin != current_pin:
                    return False, "PIN is already in use by another account."
                if new_pin == current_pin:
                    return True, "Admin PIN is unchanged."

                result = conn.execute(
                    "UPDATE users SET pin=? WHERE pin=? AND role='Owner'",
                    (new_pin, current_pin),
                )
                if result.rowcount != 1:
                    return False, "Admin account not found."

            return True, "Admin PIN updated successfully."
        except sqlite3.IntegrityError:
            return False, "PIN is already in use by another account."
        except sqlite3.Error as e:
            logger.warning("change_admin_pin failed: %s", e)
            return False, "Failed to update admin PIN."

    def check_login(self, pin):
        user = self.get_user_by_pin(pin)
        return user["role"] if user else None

    def get_pin_lockout_state(self, pin_key):
        safe_key = str(pin_key).strip() or "EMPTY"

        now = _utc_now()
        with self._transaction() as conn:
            row = conn.execute(
                """
                SELECT failed_count, lock_until, admin_locked
                FROM login_lockouts
                WHERE pin_key=?
                LIMIT 1
                """,
                (safe_key,),
            ).fetchone()
            if not row:
                return {"failed_count": 0, "lock_until": None, "admin_locked": False}

            failed_count = int(row[0] or 0)
            lock_until = _parse_utc_timestamp(row[1])
            admin_locked = bool(row[2])

            if lock_until and lock_until <= now:
                conn.execute(
                    "UPDATE login_lockouts SET lock_until=NULL, updated_at=? WHERE pin_key=?",
                    (_utc_now_str(), safe_key),
                )
                lock_until = None

        return {
            "failed_count": failed_count,
            "lock_until": lock_until,
            "admin_locked": admin_locked,
        }

    def record_failed_pin_attempt(self, pin_key, lock_threshold, admin_threshold, lock_seconds):
        safe_key = str(pin_key).strip() or "EMPTY"
        lock_threshold = int(lock_threshold)
        admin_threshold = int(admin_threshold)
        lock_seconds = int(lock_seconds)
        now = _utc_now()
        updated_at = _utc_now_str()

        with self._transaction() as conn:
            row = conn.execute(
                "SELECT failed_count FROM login_lockouts WHERE pin_key=? LIMIT 1",
                (safe_key,),
            ).fetchone()
            failed_count = int(row[0] or 0) if row else 0
            failed_count += 1

            admin_locked = failed_count >= admin_threshold
            lock_until = None
            if not admin_locked and failed_count == lock_threshold:
                lock_until = now + datetime.timedelta(seconds=lock_seconds)

            lock_until_str = lock_until.strftime("%Y-%m-%d %H:%M:%S") if lock_until else None
            if row:
                conn.execute(
                    """
                    UPDATE login_lockouts
                    SET failed_count=?, lock_until=?, admin_locked=?, updated_at=?
                    WHERE pin_key=?
                    """,
                    (failed_count, lock_until_str, int(admin_locked), updated_at, safe_key),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO login_lockouts (pin_key, failed_count, lock_until, admin_locked, updated_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (safe_key, failed_count, lock_until_str, int(admin_locked), updated_at),
                )

        return {
            "failed_count": failed_count,
            "lock_until": lock_until,
            "admin_locked": admin_locked,
        }

    def reset_pin_lockout(self, pin_key):
        safe_key = str(pin_key).strip()
        if not safe_key:
            return

        with self._transaction() as conn:
            conn.execute("DELETE FROM login_lockouts WHERE pin_key=?", (safe_key,))

    def set_pin_admin_lock(self, pin_key):
        safe_key = str(pin_key).strip() or "EMPTY"
        updated_at = _utc_now_str()

        with self._transaction() as conn:
            row = conn.execute(
                "SELECT failed_count FROM login_lockouts WHERE pin_key=? LIMIT 1",
                (safe_key,),
            ).fetchone()
            failed_count = int(row[0] or 0) if row else 0

            if row:
                conn.execute(
                    """
                    UPDATE login_lockouts
                    SET admin_locked=1, lock_until=NULL, updated_at=?
                    WHERE pin_key=?
                    """,
                    (updated_at, safe_key),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO login_lockouts (pin_key, failed_count, lock_until, admin_locked, updated_at)
                    VALUES (?, ?, NULL, 1, ?)
                    """,
                    (safe_key, failed_count, updated_at),
                )

    def reset_all_pin_lockouts(self):
        with self._transaction() as conn:
            conn.execute("DELETE FROM login_lockouts")

    def _fetch_cloud_rows(self, query_path):
        supabase_url = str(os.getenv("SUPABASE_URL", "")).strip().rstrip("/")
        supabase_key = str(os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")).strip()
        
        if not supabase_url or not supabase_key:
            return None, "Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY in environment."

        endpoint = f"{supabase_url}/rest/v1/{query_path}"
        headers = {
            "apikey": supabase_key,
            "Authorization": f"Bearer {supabase_key}",
        }
        
        req = urllib.request.Request(endpoint, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=12) as response:
                payload = response.read().decode("utf-8", errors="replace")
            return json.loads(payload), ""
        except Exception as e:
            return None, str(e)

    def pull_all_products(self):
        try:
            import urllib.request, json
            supabase_url = str(os.getenv("SUPABASE_URL", "")).strip().rstrip("/")
            supabase_key = str(os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")).strip()
            
            if not supabase_url or not supabase_key:
                return False, "Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY."
            
            endpoint = f"{supabase_url}/rest/v1/products?select=*"
                
            headers = {
                "apikey": supabase_key,
                "Authorization": f"Bearer {supabase_key}"
            }
            
            req = urllib.request.Request(endpoint, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as response:
                cloud_data = json.loads(response.read().decode('utf-8'))
                
            if not cloud_data:
                with self._transaction() as conn:
                    conn.execute("DELETE FROM products")
                return True, "Cloud database is empty. Local database cleared."
                
            pulled_count = 0
            with self._transaction() as conn:
                conn.execute("DELETE FROM products")
                
                for row in cloud_data:
                    p_name = row.get("name")
                    if not p_name: continue
                    
                    p_id = row.get("id")
                    if p_id is None: continue
                    
                    price = float(row.get("price", 0))
                    stock = float(row.get("stock", 0))
                    image_path = row.get("image_path", "")
                    deleted = int(row.get("deleted", 0))
                    
                    conn.execute(
                        """
                        INSERT INTO products (id, name, price, stock, image_path, deleted)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """, (p_id, p_name, price, stock, image_path, deleted)
                    )
                    pulled_count += 1
                    
            return True, f"Pulled {pulled_count} product(s)."
        except Exception as e:
            logger.error("pull_all_products error: %s", str(e))
            return False, f"Pull error: {str(e)}"

    def push_inventory_to_supabase(self):
        try:
            supabase_url = str(os.getenv("SUPABASE_URL", "")).strip().rstrip("/")
            supabase_key = str(os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")).strip()
            
            if not supabase_url or not supabase_key:
                return False, "Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY in environment."

            endpoint = f"{supabase_url}/rest/v1/products"
            headers = {
                "apikey": supabase_key,
                "Authorization": f"Bearer {supabase_key}",
                "Content-Type": "application/json",
                "Prefer": "resolution=merge-duplicates"
            }
            
            # Step 1: Clear Supabase
            try:
                del_req = urllib.request.Request(f"{endpoint}?id=gt.0", headers=headers, method="DELETE")
                with urllib.request.urlopen(del_req, timeout=12) as response:
                    response.read()
            except urllib.error.HTTPError as e:
                err_body = e.read().decode('utf-8', errors='replace')
                logger.error("Supabase DELETE HTTP Error: %s", err_body)
                return False, f"Supabase Delete Error: {err_body}"

            # Step 2: Push active local products
            with self._connection() as conn:
                local_products = conn.execute("SELECT id, name, price, stock, deleted FROM products WHERE deleted = 0").fetchall()
                
            payload_list = [
                {
                    "id": p[0],
                    "name": p[1],
                    "price": float(p[2]),
                    "stock": float(p[3]),
                    "deleted": bool(p[4])
                }
                for p in local_products
            ]
            if payload_list:
                payload_bytes = json.dumps(payload_list).encode('utf-8')
                req = urllib.request.Request(f"{endpoint}?on_conflict=id", data=payload_bytes, headers=headers, method="POST")
                try:
                    with urllib.request.urlopen(req, timeout=12) as response:
                        response.read() # Read response to ensure completion
                except urllib.error.HTTPError as e:
                    err_body = e.read().decode('utf-8', errors='replace')
                    logger.error("Supabase POST HTTP Error: %s", err_body)
                    return False, f"Supabase POST Error: {err_body}"
                    
            return True, "Local inventory successfully pushed to Cloud."
        except Exception as e:
            logger.error("push_inventory_to_supabase Exception: %s", str(e))
            return False, str(e)

    def _push_adjustment_to_cloud(
        self, product_name, quantity, adjustment_type, notes, timestamp, client_id
    ):
        try:
            supabase_url = str(os.getenv("SUPABASE_URL", "")).strip().rstrip("/")
            supabase_key = str(os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")).strip()
            
            if not supabase_url or not supabase_key:
                return False, "Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY in environment."

            endpoint = f"{supabase_url}/rest/v1/inventory_adjustments"
            headers = {
                "apikey": supabase_key,
                "Authorization": f"Bearer {supabase_key}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal"
            }
            
            payload = {
                "product_name": product_name,
                "quantity": quantity,
                "adjustment_type": adjustment_type,
                "notes": notes,
                "timestamp": timestamp,
                "client_id": client_id,
            }
            payload_bytes = json.dumps(payload).encode('utf-8')
            
            req = urllib.request.Request(endpoint, data=payload_bytes, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=12) as response:
                response.read()
                
            return True, ""
        except Exception as e:
            return False, str(e)

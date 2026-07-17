import sys
import os
import sqlite3

# Ensure we can import config
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config import DB_PATH

def migrate_products():
    print(f"Connecting to database at {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    
    try:
        # a) Create a new table without the UNIQUE constraint on name
        # Note: We must also include the 'deleted' column from the previous migration!
        conn.execute("""
            CREATE TABLE products_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL CHECK(price >= 0),
                stock REAL NOT NULL CHECK(stock >= 0),
                image_path TEXT,
                deleted INTEGER NOT NULL DEFAULT 0
            )
        """)
        
        # b) Copy existing data
        conn.execute("""
            INSERT INTO products_new (id, name, price, stock, image_path, deleted)
            SELECT id, name, price, stock, image_path, deleted
            FROM products
        """)
        
        # c) Drop old table
        conn.execute("DROP TABLE products")
        
        # d) Rename new table to original
        conn.execute("ALTER TABLE products_new RENAME TO products")
        
        # Also need to recreate any indexes on products
        conn.execute("CREATE INDEX IF NOT EXISTS idx_products_name_norm ON products(LOWER(TRIM(name)))")
        
        conn.commit()
        print("Migration complete. UNIQUE constraint removed from products.name.")
    except Exception as e:
        conn.rollback()
        print(f"Migration failed: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    migrate_products()

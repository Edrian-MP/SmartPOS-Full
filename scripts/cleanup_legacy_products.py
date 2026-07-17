import sys
import os
import sqlite3

# Ensure we can import config
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config import DB_PATH

def cleanup_legacy():
    print(f"Connecting to database at {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    
    try:
        # Delete IDs between 9 and 15
        print("Deleting legacy records (ID between 9 and 15)...")
        cursor = conn.execute("DELETE FROM products WHERE id BETWEEN 9 AND 15")
        print(f"Deleted {cursor.rowcount} records.")
        
        # Count remaining active records
        count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        print(f"Active records remaining in the local database: {count}")
        
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Cleanup failed: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    cleanup_legacy()

import sqlite3
import os

def run():
    db_path = os.path.join(os.path.dirname(__file__), "..", "data", "smart_pos.db")
    if not os.path.exists(db_path):
        print("Database not found at", db_path)
        return

    conn = sqlite3.connect(db_path, timeout=10)
    cursor = conn.cursor()
    
    print("Fetching records...")
    cursor.execute("SELECT rowid, product_name, timestamp FROM inventory_adjustments ORDER BY rowid ASC")
    rows = cursor.fetchall()
    count_before = len(rows)
    
    seen = {}
    to_delete = []
    
    for r in rows:
        rowid = r[0]
        key = (r[1], r[2])
        if key in seen:
            to_delete.append(rowid)
        else:
            seen[key] = rowid
            
    print(f"Found {len(to_delete)} duplicates to delete.")
    
    if to_delete:
        # Batch delete
        chunk_size = 900
        for i in range(0, len(to_delete), chunk_size):
            chunk = to_delete[i:i+chunk_size]
            placeholders = ",".join("?" * len(chunk))
            cursor.execute(f"DELETE FROM inventory_adjustments WHERE rowid IN ({placeholders})", chunk)
        conn.commit()
    
    cursor.execute("SELECT COUNT(*) FROM inventory_adjustments")
    count_after = cursor.fetchone()[0]
    
    print(f"Cleanup complete. Deleted {len(to_delete)} duplicate adjustments.")
    print(f"Active unique adjustments remaining: {count_after}")

if __name__ == "__main__":
    run()

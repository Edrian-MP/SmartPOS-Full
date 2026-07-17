import sqlite3
import os

def run():
    db_path = os.path.join(os.path.dirname(__file__), "..", "data", "smart_pos.db")
    if not os.path.exists(db_path):
        print("Database not found at", db_path)
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get total count before
    cursor.execute("SELECT COUNT(*) FROM inventory_adjustments")
    count_before = cursor.fetchone()[0]
    
    # Delete duplicates keeping the highest rowid
    cursor.execute('''
        DELETE FROM inventory_adjustments
        WHERE rowid NOT IN (
            SELECT MAX(rowid)
            FROM inventory_adjustments
            GROUP BY product_name, timestamp
        )
    ''')
    conn.commit()
    
    cursor.execute("SELECT COUNT(*) FROM inventory_adjustments")
    count_after = cursor.fetchone()[0]
    
    print(f"Cleanup complete. Deleted {count_before - count_after} duplicate adjustments.")
    print(f"Active unique adjustments remaining: {count_after}")

if __name__ == "__main__":
    run()

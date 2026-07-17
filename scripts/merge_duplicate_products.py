import sys
import os
import sqlite3

# Ensure we can import config
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config import DB_PATH

def merge_duplicates():
    print(f"Connecting to database at {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    # Check if table exists
    tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='products'").fetchall()
    if not tables:
        print("Table 'products' does not exist yet. Exiting.")
        return
        
    # Group by lowercase name
    rows = conn.execute("SELECT id, name, price, stock, image_path FROM products ORDER BY id ASC").fetchall()
    
    grouped = {}
    for r in rows:
        norm_name = str(r['name']).strip().lower()
        if norm_name not in grouped:
            grouped[norm_name] = []
        grouped[norm_name].append(dict(r))
        
    for name, duplicates in grouped.items():
        if len(duplicates) > 1:
            print(f"Found duplicates for '{name}': {len(duplicates)} items")
            # Sort by ID descending (keep latest)
            duplicates.sort(key=lambda x: x['id'], reverse=True)
            keeper = duplicates[0]
            deleteds = duplicates[1:]
            
            print(f"  Keeping ID {keeper['id']} ({keeper['name']})")
            for d in deleteds:
                print(f"  Deleting duplicate ID {d['id']}")
                conn.execute("DELETE FROM products WHERE id = ?", (d['id'],))
                
    conn.commit()
    conn.close()
    print("Merge complete.")

if __name__ == '__main__':
    merge_duplicates()

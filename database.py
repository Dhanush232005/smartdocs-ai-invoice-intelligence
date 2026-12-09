import sqlite3, json
from datetime import datetime, timezone

DB = "invoices.db"

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT, vendor TEXT, invoice_number TEXT,
            status TEXT, payload TEXT, created_at TEXT
        )""")

def find_duplicate(vendor, invoice_number):
    if not vendor or not invoice_number: return None
    with sqlite3.connect(DB) as con:
        row = con.execute("""SELECT id FROM invoices
            WHERE lower(trim(vendor)) = lower(trim(?))
            AND lower(trim(invoice_number)) = lower(trim(?)) LIMIT 1""",
            (vendor, invoice_number)).fetchone()
    return row[0] if row else None

def save_invoice(filename, data, status):
    with sqlite3.connect(DB) as con:
        cur = con.execute("""INSERT INTO invoices
            (filename, vendor, invoice_number, status, payload, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (filename, data.get("vendor_name"), data.get("invoice_number"),
             status, json.dumps(data), datetime.now(timezone.utc).isoformat()))
        return cur.lastrowid

def get_history():
    with sqlite3.connect(DB) as con:
        rows = con.execute("""SELECT id, filename, vendor, invoice_number, status, created_at
            FROM invoices ORDER BY id DESC LIMIT 100""").fetchall()
    return [{"ID":r[0],"File":r[1],"Vendor":r[2],"Invoice":r[3],"Status":r[4],"Saved at":r[5]} for r in rows]

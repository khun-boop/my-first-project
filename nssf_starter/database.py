"""STEP 3: Put the clinic list into a small database file (SQLite)."""
import csv
import sqlite3

DB_FILE = "clinics.db"


def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # lets us read columns by name
    return conn


def load_csv(path="clinics_sample.csv"):
    conn = get_conn()
    conn.execute("DROP TABLE IF EXISTS clinics")
    conn.execute(
        """CREATE TABLE clinics (
            id INTEGER PRIMARY KEY,
            name TEXT, scheme TEXT,   -- scheme: 'general' or 'occupational'
            lat REAL, lon REAL,
            phone TEXT, type TEXT
        )"""
    )
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            conn.execute(
                "INSERT INTO clinics (name, scheme, lat, lon, phone, type) VALUES (?,?,?,?,?,?)",
                (row["name"], row["scheme"], float(row["lat"]), float(row["lon"]),
                 row["phone"], row["type"]),
            )
    conn.commit()
    count = conn.execute("SELECT COUNT(*) FROM clinics").fetchone()[0]
    conn.close()
    return count


if __name__ == "__main__":
    print("Loaded", load_csv(), "clinics into", DB_FILE)

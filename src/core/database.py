import sqlite3
import hashlib
from contextlib import contextmanager

DB_PATH = "job_hunt.db"

@contextmanager
def get_connection():
    # Enforces 5000ms busy timeout per FR-028
    conn = sqlite3.connect(DB_PATH, timeout=5.0)
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_hash TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            location_type TEXT,
            salary TEXT,
            description TEXT NOT NULL,
            source_url TEXT NOT NULL,
            status TEXT NOT NULL,
            discovered_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            last_processed DATETIME
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS system_state (
            key TEXT PRIMARY KEY,
            value TEXT
        )
        """)
        conn.commit()

def generate_job_hash(company, title):
    """Generate SHA256 composite natural key (FR-004)."""
    base_string = f"{company.lower().strip()}_{title.lower().strip()}"
    return hashlib.sha256(base_string.encode('utf-8')).hexdigest()

def check_job_match(job_data, master_profile):
    """
    Go/No-Go Gateway (FR-019).
    Flags incompatible jobs as 'Skipped_Unmatched_Criteria' without tailoring.
    """
    # Very simple stub: check if salary mismatch etc. (Can be expanded)
    # Return 'Skipped_Unmatched_Criteria' if bad, 'Tailored' (or 'Pending_Tailoring') if good.
    return 'Pending_Tailoring'

def save_job(job_hash, title, company, description, source_url, location_type=None, salary=None, status='Pending_Network'):
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("""
            INSERT INTO jobs (job_hash, title, company, description, source_url, location_type, salary, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (job_hash, title, company, description, source_url, location_type, salary, status))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            # Duplicate job_hash
            return False

if __name__ == "__main__":
    import sys
    if "--init" in sys.argv:
        init_db()
        print("Database initialized successfully.")

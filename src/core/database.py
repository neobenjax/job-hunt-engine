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

def check_job_match(job_data, master_profile=None):
    """
    Go/No-Go Gateway (FR-019).
    Flags incompatible jobs as 'Skipped_Unmatched_Criteria' without tailoring.
    """
    import os
    import json
    import re
    
    criteria_path = os.path.join("config", "search_criteria.json")
    if not os.path.exists(criteria_path):
        # If criteria config is missing, default to pending tailoring
        return 'Pending_Tailoring'
        
    try:
        with open(criteria_path, 'r', encoding='utf-8') as f:
            criteria = json.load(f)
    except Exception as e:
        # If parsing fails, log and fallback
        return 'Pending_Tailoring'
        
    # 1. Match Title (Case-insensitive substring match)
    job_title = job_data.get('title', '').strip().lower()
    target_titles = criteria.get('target_titles', [])
    if target_titles:
        title_matched = False
        for t in target_titles:
            if t.strip().lower() in job_title:
                title_matched = True
                break
        if not title_matched:
            return 'Skipped_Unmatched_Criteria'
            
    # 2. Match Location Type (Case-insensitive match)
    job_loc = job_data.get('location_type')
    allowed_locations = criteria.get('allowed_locations', [])
    if job_loc and allowed_locations:
        loc_matched = False
        for loc in allowed_locations:
            if loc.strip().lower() == job_loc.strip().lower():
                loc_matched = True
                break
        if not loc_matched:
            return 'Skipped_Unmatched_Criteria'
            
    # 3. Match Salary Floor
    salary_str = job_data.get('salary')
    min_salary = criteria.get('min_salary')
    if salary_str and min_salary:
        # Extract all numbers from salary string
        s = salary_str.lower().replace(",", "")
        matches = re.findall(r'\b\d+(?:\.\d+)?\s*k?\b', s)
        nums = []
        for m in matches:
            val_str = m.replace(" ", "")
            if val_str.endswith("k"):
                try:
                    nums.append(float(val_str[:-1]) * 1000)
                except:
                    pass
            else:
                try:
                    val = float(val_str)
                    if val < 1000:
                        val *= 1000
                    nums.append(val)
                except:
                    pass
                    
        if nums:
            # If there are numbers, check if the max of the range is below the floor
            max_job_salary = max(nums)
            if max_job_salary < min_salary:
                return 'Skipped_Unmatched_Criteria'
                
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

def get_last_run_date():
    """Retrieve last_run_date from system_state table."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM system_state WHERE key = 'last_run_date'")
        row = cursor.fetchone()
        return row[0] if row else None

def set_last_run_date(date_str):
    """Save last_run_date to system_state table."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO system_state (key, value) VALUES ('last_run_date', ?)
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """, (date_str,))
        conn.commit()

if __name__ == "__main__":
    import sys
    if "--init" in sys.argv:
        init_db()
        print("Database initialized successfully.")


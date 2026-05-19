# Data Model

## SQLite Schema

### Table: `jobs`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `job_hash`: TEXT UNIQUE NOT NULL (Generated via `SHA256(Lower(Company) + Lower(Job Title))`)
- `title`: TEXT NOT NULL
- `company`: TEXT NOT NULL
- `location_type`: TEXT
- `salary`: TEXT
- `description`: TEXT NOT NULL
- `source_url`: TEXT NOT NULL
- `status`: TEXT NOT NULL (Enum: 'Pending_Network', 'Skipped_Unmatched_Criteria', 'Tailored', 'Applied', 'Archived')
- `discovered_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
- `last_processed`: DATETIME

### Table: `system_state`
- `key`: TEXT PRIMARY KEY
- `value`: TEXT
(Used for storing `last_run_date` for Catch-Up execution)

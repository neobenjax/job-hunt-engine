import sys
import os

# Add parent directory to sys.path if not running from src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import get_connection

def list_tailored_jobs():
    """List jobs that have been tailored but not yet applied or archived."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, company, status FROM jobs WHERE status = 'Tailored'")
        jobs = cursor.fetchall()
        
    if not jobs:
        print("No jobs currently in 'Tailored' status.")
        return []
        
    print(f"\n--- Tailored Jobs ({len(jobs)}) ---")
    for job in jobs:
        print(f"[{job[0]}] {job[1]} at {job[2]} (Status: {job[3]})")
    return jobs

def update_job_status(job_id, new_status):
    """Update job status to 'Applied' or 'Archived'."""
    valid_statuses = ['Applied', 'Archived']
    if new_status not in valid_statuses:
        print(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
        return False
        
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE jobs SET status = ? WHERE id = ?", (new_status, job_id))
        if cursor.rowcount > 0:
            conn.commit()
            print(f"Successfully updated Job ID {job_id} to '{new_status}'.")
            return True
        else:
            print(f"Job ID {job_id} not found.")
            return False

def interactive_crm():
    print("Welcome to the Job-Hunt Engine CLI CRM")
    while True:
        jobs = list_tailored_jobs()
        if not jobs:
            break
            
        print("\nCommands:")
        print("  <job_id> applied   - Mark job as Applied")
        print("  <job_id> archived  - Mark job as Archived")
        print("  q                  - Quit")
        
        cmd = input("Enter command: ").strip().lower()
        if cmd == 'q' or cmd == 'quit':
            break
            
        parts = cmd.split()
        if len(parts) == 2:
            try:
                job_id = int(parts[0])
                status_raw = parts[1]
                status_map = {'applied': 'Applied', 'archived': 'Archived'}
                
                if status_raw in status_map:
                    update_job_status(job_id, status_map[status_raw])
                else:
                    print("Invalid action. Use 'applied' or 'archived'.")
            except ValueError:
                print("Invalid Job ID. Please enter a number.")
        else:
            print("Invalid command format.")

if __name__ == "__main__":
    if "--update" in sys.argv:
        interactive_crm()
    else:
        print("Usage: python src/cli/crm.py --update")

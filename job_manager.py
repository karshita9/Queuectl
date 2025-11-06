from datetime import datetime
import json
from storage import add_job, get_jobs_by_state, init_db

def enqueue(job_json):
    """Add a new job to the queue"""
    job = json.loads(job_json)
    job.setdefault("state", "pending")
    job.setdefault("attempts", 0)
    job.setdefault("max_retries", 3)
    now = datetime.utcnow().isoformat()
    job.setdefault("created_at", now)
    job.setdefault("updated_at", now)
    add_job(job)
    print(f"✅ Job '{job['id']}' added successfully!")

def list_jobs(state):
    """List all jobs in a specific state"""
    rows = get_jobs_by_state(state)
    if not rows:
        print(f"No jobs found with state '{state}'.")
        return
    print(f"\nJobs with state: {state}\n" + "-" * 40)
    for row in rows:
        print(f"ID={row[0]} | CMD={row[1]} | STATE={row[2]} | ATTEMPTS={row[3]}")

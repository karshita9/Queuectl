import json
from datetime import datetime
from storage import add_job, get_jobs_by_state


def enqueue(job_json):
    """
    Add a new job to the queue (defaults to state='pending')
    """
    job = json.loads(job_json)
    now = datetime.utcnow().isoformat()

    # Ensure required fields exist with defaults
    job.setdefault("state", "pending")
    job.setdefault("attempts", 0)
    job.setdefault("max_retries", 3)
    job.setdefault("created_at", now)
    job.setdefault("updated_at", now)

    add_job(job)
    print(f"✅ Job '{job['id']}' added successfully!")


def list_jobs(state):
    """
    List jobs by their state (pending, completed, failed, etc.)
    """
    rows = get_jobs_by_state(state)
    if not rows:
        print(f"No jobs found with state '{state}'.")
        return

    print(f"\n🗂️ Jobs with state: {state}\n" + "-" * 40)
    for r in rows:
        print(f"ID={r[0]} | CMD={r[1]} | ATTEMPTS={r[3]} | MAX_RETRY={r[4]} | UPDATED={r[6]}")

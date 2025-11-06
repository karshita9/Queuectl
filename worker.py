import json
import time
import subprocess
from datetime import datetime
from storage import (
    get_next_pending_job,
    update_job_state,
    increment_attempt,
    move_to_dlq,
)


def ts():
    """Timestamp for logs"""
    return datetime.now().strftime("[%H:%M:%S]")


def load_config():
    """Load retry and backoff settings"""
    try:
        with open("config.json", "r") as f:
            return json.load(f)
    except Exception:
        return {"max_retries": 3, "backoff_base": 2}


def run_worker(worker_id):
    print(f"{ts()} 🚀 Worker {worker_id} started.")

    while True:
        job = get_next_pending_job()
        if not job:
            print(f"{ts()} [Worker {worker_id}] ✅ No pending jobs left. Worker exiting.")
            break

        job_id, cmd, state, attempts, max_retries, *_ = job
        print(f"{ts()} [Worker {worker_id}] 🏁 Processing job {job_id}: {cmd}", flush=True)

        update_job_state(job_id, "processing")

        try:
            result = subprocess.run(cmd, shell=True)
            if result.returncode == 0:
                update_job_state(job_id, "completed")
                print(f"{ts()} [Worker {worker_id}] ✅ Job {job_id} completed successfully.")
                continue
            else:
                raise Exception(f"Command failed with code {result.returncode}")

        except Exception as e:
            config = load_config()
            cfg_max_retries = config.get("max_retries", 3)
            base = config.get("backoff_base", 2)

            increment_attempt(job_id)
            current_attempt = attempts + 1

            if current_attempt >= cfg_max_retries:
                move_to_dlq(job_id, str(e))
                print(f"{ts()} [Worker {worker_id}] 💀 Job {job_id} moved to DLQ after {cfg_max_retries} retries.")
            else:
                delay = base ** current_attempt
                if delay > 4:   # limit delay for demo
                    delay = 4
                print(f"{ts()} [Worker {worker_id}] ⚠️ Job {job_id} failed (attempt {current_attempt}). Retrying in {delay}s...")
                update_job_state(job_id, "failed")
                time.sleep(delay)
                update_job_state(job_id, "pending")

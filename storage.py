import sqlite3
from datetime import datetime

DB_NAME = "jobs.db"

def get_conn():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY,
                    command TEXT,
                    state TEXT DEFAULT 'pending',
                    attempts INTEGER DEFAULT 0,
                    max_retries INTEGER DEFAULT 3,
                    created_at TEXT,
                    updated_at TEXT
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS dlq (
                    id TEXT PRIMARY KEY,
                    command TEXT,
                    reason TEXT,
                    created_at TEXT
                )''')
    conn.commit()
    conn.close()

def add_job(job):
    conn = get_conn()
    c = conn.cursor()
    c.execute('''INSERT OR REPLACE INTO jobs 
                 (id, command, state, attempts, max_retries, created_at, updated_at)
                 VALUES (?,?,?,?,?,?,?)''', (
        job["id"],
        job["command"],
        job.get("state", "pending"),
        job.get("attempts", 0),
        job.get("max_retries", 3),
        job.get("created_at", datetime.utcnow().isoformat()),
        job.get("updated_at", datetime.utcnow().isoformat())
    ))
    conn.commit()
    conn.close()

def get_jobs_by_state(state):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM jobs WHERE state=?", (state,))
    rows = c.fetchall()
    conn.close()
    return rows

def get_next_pending_job():
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM jobs WHERE state='pending' ORDER BY created_at ASC LIMIT 1")
    job = c.fetchone()
    conn.close()
    return job

def update_job_state(job_id, state):
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE jobs SET state=?, updated_at=? WHERE id=?",
              (state, datetime.utcnow().isoformat(), job_id))
    conn.commit()
    conn.close()

def increment_attempt(job_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE jobs SET attempts=attempts+1, updated_at=? WHERE id=?",
              (datetime.utcnow().isoformat(), job_id))
    conn.commit()
    conn.close()

def move_to_dlq(job_id, reason):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, command FROM jobs WHERE id=?", (job_id,))
    job = c.fetchone()
    if job:
        c.execute("INSERT OR REPLACE INTO dlq VALUES (?,?,?,?)",
                  (job[0], job[1], reason, datetime.utcnow().isoformat()))
        c.execute("DELETE FROM jobs WHERE id=?", (job_id,))
    conn.commit()
    conn.close()

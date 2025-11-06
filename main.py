import click
import threading
import json
from job_manager import enqueue, list_jobs
from worker import run_worker
from storage import init_db, get_conn


@click.group()
def cli():
    """QueueCTL - CLI Job Queue"""
    pass


#  ENQUEUE 
@cli.command()
@click.argument('job_json', nargs=-1, required=False)
def enqueue_job(job_json):
    """Add a new job to the queue"""
    init_db()

    # Allow manual entry in case PowerShell messes up JSON quoting
    if not job_json:
        job_json = input("Enter job JSON: ")
    else:
        job_json = " ".join(job_json)

    enqueue(job_json)


#  WORKER 
@cli.command()
@click.option('--count', default=1, help='Number of workers')
def worker(count):
    """Start worker(s)"""
    init_db()
    for i in range(count):
        t = threading.Thread(target=run_worker, args=(i + 1,))
        t.daemon = True
        t.start()

    click.echo(f"{count} worker(s) started. Press Ctrl+C to stop.")
    try:
        while True:
            pass
    except KeyboardInterrupt:
        click.echo("🛑 Shutting down workers...")


#  LIST JOBS 
@cli.command()
@click.option('--state', default='pending', help='Job state')
def list(state):
    """List jobs by state"""
    init_db()
    list_jobs(state)


#  DLQ MANAGEMENT 
@cli.group()
def dlq():
    """Manage Dead Letter Queue (DLQ)"""
    pass


@dlq.command("list")
def dlq_list():
    """List all jobs in the DLQ"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM dlq")
    rows = c.fetchall()
    conn.close()

    if not rows:
        print(" DLQ is empty.")
        return

    print("\n Dead Letter Queue\n" + "-" * 40)
    for row in rows:
        print(f"ID={row[0]} | CMD={row[1]} | REASON={row[2]}")


@dlq.command("retry")
@click.argument("job_id")
def dlq_retry(job_id):
    """Retry a job from the DLQ"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, command FROM dlq WHERE id=?", (job_id,))
    row = c.fetchone()

    if not row:
        print(f"No job with ID '{job_id}' found in DLQ.")
        conn.close()
        return

    # Re-enqueue the job
    from job_manager import enqueue
    import json
    new_job = json.dumps({
        "id": row[0],
        "command": row[1],
        "state": "pending",
        "attempts": 0,
        "max_retries": 3
    })
    enqueue(new_job)
    c.execute("DELETE FROM dlq WHERE id=?", (job_id,))
    conn.commit()
    conn.close()
    print(f"🔁 Job '{job_id}' moved back to queue for retry.")


# STATUS 
@cli.command()
def status():
    """Show summary of all job states"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT state, COUNT(*) FROM jobs GROUP BY state")
    rows = c.fetchall()
    conn.close()

    print("\n📊 Job Status Summary\n" + "-" * 40)
    if not rows:
        print("No jobs found.")
    else:
        for state, count in rows:
            print(f"{state.capitalize():<12}: {count}")


# CONFIG MANAGEMENT
@cli.group()
def config():
    """Manage configuration settings"""
    pass


@config.command("show")
def show_config():
    """Show current configuration"""
    try:
        with open("config.json", "r") as f:
            cfg = json.load(f)
        print("\n⚙️ Current Configuration\n" + "-" * 30)
        for k, v in cfg.items():
            print(f"{k}: {v}")
    except FileNotFoundError:
        print("⚠️ config.json not found.")


@config.command("set")
@click.argument("key")
@click.argument("value")
def set_config(key, value):
    """Set a configuration key-value pair"""
    try:
        with open("config.json", "r") as f:
            cfg = json.load(f)
    except FileNotFoundError:
        cfg = {}

    if value.isdigit():
        value = int(value)

    cfg[key] = value

    with open("config.json", "w") as f:
        json.dump(cfg, f, indent=4)
    print(f"✅ Updated config: {key} = {value}")


#  ENTRY POINT 
if __name__ == "__main__":
    cli()

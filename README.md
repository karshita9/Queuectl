QueueCTL - CLI-Based Background Job Queue System
Tech Stack

Language: Python
Database: SQLite
CLI Framework: Click
Libraries Used: click, tabulate, sqlite3, subprocess, datetime, json, threading

1. Objective

QueueCTL is a command-line based background job queue system that manages background jobs with worker processes, retries failed tasks using exponential backoff, and maintains a Dead Letter Queue (DLQ) for permanently failed jobs.
It is designed to simulate a minimal yet production-like job queueing system suitable for backend services and distributed job runners.

2. Features

Add (enqueue) and manage background jobs from the CLI
Process jobs using one or more worker threads
Retry failed jobs automatically with exponential backoff
Move permanently failed jobs to a Dead Letter Queue (DLQ)
Persistent job data using SQLite (survives restarts)
Configurable retry count and backoff base via CLI
Graceful shutdown for workers
Clear status and listing commands for monitoring

3. Job Specification

Each job follows the structure below:
{
  "id": "unique-job-id",
  "command": "echo 'Hello World'",
  "state": "pending",
  "attempts": 0,
  "max_retries": 3,
  "created_at": "2025-11-04T10:30:00Z",
  "updated_at": "2025-11-04T10:30:00Z"
}

4. Job Lifecycle

State	Description
pending	Waiting to be picked up by a worker
processing	Currently being executed
completed	Successfully executed
failed	Failed but can be retried
dead	Permanently failed and moved to DLQ

5. Setup Instructions

Prerequisites
Python 3.12+
Git installed on your system
Installation Steps
# Clone the repository
git clone https://github.com/<your-username>/Queuectl.git
cd Queuectl
# Create a virtual environment
python -m venv venv
. .\venv\Scripts\Activate.ps1   # (Windows PowerShell)
# Install dependencies
pip install click tabulate
# Initialize database and config
python main.py config show

6. CLI Usage Examples
Enqueue a Job
python main.py enqueue-job
Enter job JSON: {"id":"job1","command":"echo Hello World"}

Start Worker(s)
python main.py worker --count 2

Check Job Status
python main.py status

List Jobs by State
python main.py list --state pending

Manage Dead Letter Queue
python main.py dlq list
python main.py dlq retry job1

Update Configuration
python main.py config show
python main.py config set max_retries 5
python main.py config set backoff_base 3

7. Architecture Overview

Core Components:
main.py – Entry point for the CLI commands, integrates all functionalities (enqueue, list, worker, config, DLQ).
job_manager.py – Handles adding and listing jobs, managing states, and job-level operations.
worker.py – Responsible for fetching pending jobs, executing commands, and handling retries using exponential backoff.
storage.py – Provides persistent storage using SQLite and manages both jobs and dlq tables.
config.json – Stores runtime configuration such as max_retries and backoff_base.

Data Flow:

A job is enqueued and stored in the jobs table as pending.
The worker picks up a pending job and executes the command.
If it succeeds → marked as completed.
If it fails → retried using exponential backoff (delay = base ^ attempts).
If retries exceed max retries → moved to dlq.

8. Assumptions and Design Decisions

The system uses SQLite for persistence since it is lightweight, file-based, and ideal for CLI-based local projects.
Workers are implemented using Python threads, sufficient for this CLI prototype.
Commands are executed using subprocess.run() with shell execution.
Exponential backoff formula used:
delay = backoff_base ^ attempts
Configurations are stored in config.json and can be modified at runtime via CLI.

9. Testing Instructions

Below are some test scenarios verified during implementation:

Scenario	Expected Behavior
Enqueue a valid command	Job moves from pending → processing → completed
Enqueue an invalid command	Job retries based on config, then moves to DLQ
Worker restarts	Job states persist due to SQLite
Multiple workers	Jobs are processed concurrently without overlap
Update config	Changes take effect immediately

10. Example Test Run

python main.py enqueue-job
Enter job JSON: {"id":"job5","command":"echo QueueCTL Final Test"}
python main.py worker --count 1
# Output: Worker 1 started, Job completed successfully
python main.py status
# Output: Completed : 1

11. Future Improvements (Optional Enhancements)

Add job priority levels
Log job outputs to file
Add a lightweight web dashboard for monitoring

12. Author

Gunnamaneedi Karshita
B.Tech, Computer Science & Engineering
SRM University - AP

Email: karshita.work@gmail.com

GitHub: karshita9

13. Demo Video

A short CLI demonstration video has been recorded and uploaded to Google Drive.
Link: https://drive.google.com/file/d/1nE4gjKBl4_DTzPzWR5wRQZRrTHHV7Z8I/view?usp=sharing

14. License

MIT License © 2025 Gunnamaneedi Karshita

✅ Summary

This project fully implements all requirements of the QueueCTL assignment including:
Persistent job queue
Multi-worker processing
Retry with exponential backoff
Dead Letter Queue
Configuration management
Clear documentation
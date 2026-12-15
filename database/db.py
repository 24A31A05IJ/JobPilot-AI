
import sqlite3
from pathlib import Path

# Get the project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Create database folder
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Database file location
DB_PATH = DATA_DIR / "jobs.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT,
            title TEXT NOT NULL,
            company TEXT,
            location TEXT,
            job_url TEXT UNIQUE,
            status TEXT DEFAULT 'Saved',
            applied_date TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def add_application(job):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT OR IGNORE INTO applications
            (job_id, title, company, location, job_url, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(job.get("id", "")),
            job.get("title", "Not specified"),
            job.get("company", "Not specified"),
            job.get("location", "Not specified"),
            job.get("url"),
            "Saved"
        ))

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


def get_applications():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT * FROM applications
            ORDER BY id DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


def update_application_status(application_id, status):
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE applications
            SET status = ?
            WHERE id = ?
        """, (status, application_id))

        connection.commit()

    finally:
        connection.close()


def delete_application(application_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            DELETE FROM applications
            WHERE id = ?
        """, (application_id,))

        connection.commit()

    finally:
        connection.close()

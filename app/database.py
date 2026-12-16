
import sqlite3
from pathlib import Path

DATABASE = Path(__file__).resolve().parent.parent / "gateway.db"


def get_connection():
    return sqlite3.connect(str(DATABASE))


# ==========================================
# Create Database
# ==========================================

def create_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS logs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prompt TEXT,
            pii TEXT,
            injection TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'SAFE'
        )
    """)

    # Migrate existing databases without deleting old records
    cursor.execute("PRAGMA table_info(logs)")
    columns = [row[1] for row in cursor.fetchall()]

    if "status" not in columns:
        cursor.execute("""
            ALTER TABLE logs
            ADD COLUMN status TEXT DEFAULT 'SAFE'
        """)

    conn.commit()
    conn.close()


# ==========================================
# Save Audit Log
# ==========================================

def save_log(prompt, pii, injection, status):

    conn = get_connection()
    cursor = conn.cursor()

    status_value = (
        "SAFE" if status.get("safe", False) else "BLOCKED"
    )

    cursor.execute("""
        INSERT INTO logs(prompt, pii, injection, status)
        VALUES (?, ?, ?, ?)
    """, (
        prompt,
        str(pii),
        str(injection),
        status_value
    ))

    conn.commit()
    conn.close()


# ==========================================
# Get Audit Logs
# ==========================================

def get_logs():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, prompt, pii, injection, status, created_at
        FROM logs
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows


# ==========================================
# Export Audit Logs
# ==========================================

def export_logs():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, prompt, pii, status, created_at
        FROM logs
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows


# ==========================================
# Create Users Table
# ==========================================

def create_users_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT,
            username TEXT UNIQUE,
            email TEXT UNIQUE,
            password TEXT,
            reset_token TEXT
        )
    """)

    conn.commit()
    conn.close()


# ==========================================
# Register User
# ==========================================

def register_user(fullname, username, email, password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO users(fullname, username, email, password)
        VALUES (?, ?, ?, ?)
    """, (fullname, username, email, password))

    conn.commit()
    conn.close()


# ==========================================
# Login User
# ==========================================

def login_user(username, password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM users
        WHERE username=? AND password=?
    """, (username, password))

    user = cursor.fetchone()
    conn.close()

    return user


# ==========================================
# Check Email
# ==========================================

def email_exists(email):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE email=?",
        (email,)
    )

    result = cursor.fetchone()
    conn.close()

    return result is not None


# ==========================================
# Save Reset Token
# ==========================================

def save_reset_token(email, token):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET reset_token=?
        WHERE email=?
    """, (token, email))

    conn.commit()
    conn.close()


# ==========================================
# Get User By Token
# ==========================================

def get_user_by_token(token):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE reset_token=?",
        (token,)
    )

    user = cursor.fetchone()
    conn.close()

    return user


# ==========================================
# Reset Password
# ==========================================

def reset_password(token, password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET password=?, reset_token=NULL
        WHERE reset_token=?
    """, (password, token))

    conn.commit()
    conn.close()


# ==========================================
# Clear Audit Logs
# ==========================================

def clear_logs():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM logs")

    conn.commit()
    conn.close()

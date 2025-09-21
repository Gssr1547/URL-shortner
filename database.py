import sqlite3
import datetime

def init_db():
    conn = sqlite3.connect('url_shortener.db')
    c = conn.cursor()
    
    # Create table
    c.execute('''CREATE TABLE IF NOT EXISTS urls
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  original_url TEXT NOT NULL,
                  short_code TEXT UNIQUE NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  clicks INTEGER DEFAULT 0)''')
    
    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect('url_shortener.db')
    conn.row_factory = sqlite3.Row
    return conn

def add_url(original_url, short_code):
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO urls (original_url, short_code) VALUES (?, ?)",
                  (original_url, short_code))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Short code already exists
    finally:
        conn.close()

def get_original_url(short_code):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT original_url FROM urls WHERE short_code = ?", (short_code,))
    result = c.fetchone()
    conn.close()
    return result['original_url'] if result else None

def increment_clicks(short_code):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (short_code,))
    conn.commit()
    conn.close()

def get_url_stats(short_code):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT original_url, short_code, created_at, clicks FROM urls WHERE short_code = ?", (short_code,))
    result = c.fetchone()
    conn.close()
    return dict(result) if result else None
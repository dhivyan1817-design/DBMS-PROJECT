import sqlite3
import os

DB_PATH = 'stock_data.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT UNIQUE NOT NULL
        );
        
        CREATE TABLE IF NOT EXISTS alerts (
            id TEXT PRIMARY KEY,
            symbol TEXT NOT NULL,
            type TEXT NOT NULL,
            value REAL NOT NULL,
            active BOOLEAN NOT NULL DEFAULT 1
        );
        
        CREATE TABLE IF NOT EXISTS alert_history (
            id TEXT PRIMARY KEY,
            symbol TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TEXT NOT NULL
        );
    ''')
    conn.commit()
    conn.close()

# Watchlist
def get_watchlist():
    conn = get_db_connection()
    rows = conn.execute('SELECT symbol FROM watchlist').fetchall()
    conn.close()
    return [row['symbol'] for row in rows]

def add_watchlist(symbol: str):
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO watchlist (symbol) VALUES (?)', (symbol,))
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    conn.close()

def remove_watchlist(symbol: str):
    conn = get_db_connection()
    conn.execute('DELETE FROM watchlist WHERE symbol = ?', (symbol,))
    conn.commit()
    conn.close()

# Alerts
def get_alerts():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM alerts').fetchall()
    conn.close()
    return [{
        'id': r['id'], 'symbol': r['symbol'], 'type': r['type'],
        'value': r['value'], 'active': bool(r['active'])
    } for r in rows]

def add_alert(alert_id: str, symbol: str, type: str, value: float, active: bool = True):
    conn = get_db_connection()
    conn.execute('INSERT INTO alerts (id, symbol, type, value, active) VALUES (?, ?, ?, ?, ?)',
                 (alert_id, symbol, type, value, int(active)))
    conn.commit()
    conn.close()

def remove_alert(alert_id: str):
    conn = get_db_connection()
    conn.execute('DELETE FROM alerts WHERE id = ?', (alert_id,))
    conn.commit()
    conn.close()

def toggle_alert(alert_id: str, new_active_state: bool):
    conn = get_db_connection()
    conn.execute('UPDATE alerts SET active = ? WHERE id = ?', (int(new_active_state), alert_id))
    conn.commit()
    conn.close()

# Alert History
def get_history():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM alert_history ORDER BY timestamp DESC LIMIT 50').fetchall()
    conn.close()
    return [{
        'id': r['id'], 'symbol': r['symbol'], 'message': r['message'], 'timestamp': r['timestamp']
    } for r in rows]

def add_history(history_id: str, symbol: str, message: str, timestamp: str):
    conn = get_db_connection()
    conn.execute('INSERT INTO alert_history (id, symbol, message, timestamp) VALUES (?, ?, ?, ?)',
                 (history_id, symbol, message, timestamp))
    conn.commit()
    conn.close()

def clear_history():
    conn = get_db_connection()
    conn.execute('DELETE FROM alert_history')
    conn.commit()
    conn.close()

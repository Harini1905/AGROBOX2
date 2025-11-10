import sqlite3
from datetime import datetime

def get_db_connection():
    con = sqlite3.connect('agrobox.db')
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    return con, cur

def insert_data(con, cur, moisture, light, temperature, humidity):
    """Insert one complete data row."""
    ts = datetime.now().isoformat(timespec='seconds')
    cur.execute("""
        INSERT INTO sensor_readings(
            timestamp, soil_moisture, light_intensity, temperature, humidity
        ) VALUES (?, ?, ?, ?, ?);
    """, (ts, moisture, light, temperature, humidity))
    con.commit()

def read_recent(cur, limit=20):
    """Fetch recent system data."""
    cur.execute("SELECT timestamp, soil_moisture, light_intensity, temperature, humidity FROM sensor_readings ORDER BY id DESC LIMIT ?;", (limit,))
    return cur.fetchall()

def close_database(con):
    if con:
        con.close()


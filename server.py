# server.py

from flask import Flask, jsonify, request, send_from_directory
import sqlite3
import time
from datetime import datetime

app = Flask(__name__, static_folder='.') # Serve static files from the current directory
DATABASE = 'agrobox.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                soil_moisture REAL,
                light_intensity REAL,
                temperature REAL,
                humidity REAL,
                pump_state INTEGER,
                uv_state INTEGER,
                cooler_state INTEGER
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS controls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pump_state BOOLEAN NOT NULL DEFAULT FALSE,
                uv_state BOOLEAN NOT NULL DEFAULT FALSE,
                cooler_state BOOLEAN NOT NULL DEFAULT FALSE
            )
        ''')
        # Insert initial control states if table is empty
        cursor.execute('INSERT OR IGNORE INTO controls (id, pump_state, uv_state, cooler_state) VALUES (1, FALSE, FALSE, FALSE)')
        db.commit()

@app.route('/api/sensors/current', methods=['GET'])
def get_current_sensor_readings():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT soil_moisture, light_intensity, temperature, humidity FROM sensor_readings ORDER BY timestamp DESC LIMIT 1')
    latest_reading = cursor.fetchone()
    db.close()

    if latest_reading:
        return jsonify({
            'moisture': latest_reading['soil_moisture'],
            'light': latest_reading['light_intensity'],
            'temperature': latest_reading['temperature'],
            'humidity': latest_reading['humidity']
        })
    else:
        return jsonify({'message': 'No sensor readings available'}), 404

@app.route('/api/sensors/history', methods=['GET'])
def get_historical_sensor_data():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT timestamp, soil_moisture, light_intensity, temperature, humidity FROM sensor_readings ORDER BY timestamp DESC LIMIT 20')
    historical_readings = cursor.fetchall()
    db.close()

    # Reverse the order to show oldest first for charting
    historical_readings.reverse()

    data = {
        'moisture': [],
        'light': [],
        'temperature': [],
        'humidity': [],
        'timestamps': []
    }

    for reading in historical_readings:
        data['timestamps'].append(reading['timestamp'])
        data['moisture'].append(reading['soil_moisture'])
        data['light'].append(reading['light_intensity'])
        data['temperature'].append(reading['temperature'])
        data['humidity'].append(reading['humidity'])

    return jsonify(data)

@app.route('/api/debug/sensor_readings', methods=['GET'])
def debug_sensor_readings():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM sensor_readings')
    readings = cursor.fetchall()
    db.close()
    return jsonify([dict(row) for row in readings])

@app.route('/api/controls', methods=['GET'])
def get_controls():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT pump_state, uv_state, cooler_state FROM controls WHERE id = 1')
    controls = cursor.fetchone()
    db.close()

    if controls:
        return jsonify({
            'pump': {'active': bool(controls['pump_state'])},
            'uvLamp': {'active': bool(controls['uv_state'])},
            'peltier': {'active': bool(controls['cooler_state'])}
        })
    else:
        return jsonify({'message': 'Control states not found'}), 404

@app.route('/api/controls', methods=['POST'])
def update_controls():
    control_data = request.json
    db = get_db()
    cursor = db.cursor()

    pump_state = control_data.get('pump', False)
    uv_lamp_state = control_data.get('uvLamp', False)
    peltier_state = control_data.get('peltier', False)

    cursor.execute('UPDATE controls SET pump_state = ?, uv_state = ?, cooler_state = ? WHERE id = 1',
                   (pump_state, uv_lamp_state, peltier_state))
    db.commit()
    db.close()
    return jsonify({'message': 'Controls updated successfully'}), 200

def simulate_data_insertion():
    conn = get_db()
    cursor = conn.cursor()
    # Insert dummy data if the table is empty
    cursor.execute('SELECT COUNT(*) FROM sensor_readings')
    if cursor.fetchone()[0] == 0:
        timestamp = datetime.now().isoformat()
        cursor.execute('INSERT INTO sensor_readings (timestamp, soil_moisture, light_intensity, temperature, humidity, pump_state, uv_state, cooler_state) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', (timestamp, 45.0, 650.0, 24.5, 60.0, 0, 0, 0))
        timestamp = datetime.now().isoformat()
        cursor.execute('INSERT INTO sensor_readings (timestamp, soil_moisture, light_intensity, temperature, humidity, pump_state, uv_state, cooler_state) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', (timestamp, 46.0, 655.0, 24.7, 61.0, 0, 0, 0))
        timestamp = datetime.now().isoformat()
        cursor.execute('INSERT INTO sensor_readings (timestamp, soil_moisture, light_intensity, temperature, humidity, pump_state, uv_state, cooler_state) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', (timestamp, 44.0, 645.0, 24.3, 59.0, 0, 0, 0))
        conn.commit()
        print("Dummy sensor data inserted.")
    conn.close()

@app.route('/api/simulate_data', methods=['POST'])
def simulate_data():
    simulate_data_insertion()
    return jsonify({'message': 'Simulated data inserted'}), 200

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/app.js')
def serve_app_js():
    return send_from_directory('.', 'app.js')

@app.route('/styles.css')
def serve_styles_css():
    return send_from_directory('.', 'styles.css')

if __name__ == '__main__':
    with app.app_context():
        try:
            init_db()
        except Exception as e:
            print(f"Error during database initialization: {e}")
    try:
        app.run(debug=True)
    except Exception as e:
        print(f"Error during Flask application runtime: {e}")
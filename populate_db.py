import db_handler
import random
import time
from server import init_db, app

def populate_fake_data():
    with app.app_context():
        init_db()
    con, cur = db_handler.get_db_connection()
    if con:
        print("Database connection established.")
        # No need to call create_table explicitly if create_database handles it

        for _ in range(10): # Insert 10 fake data entries
            moisture = round(random.uniform(30.0, 70.0), 2)
            light = round(random.uniform(200.0, 800.0), 2)
            temperature = round(random.uniform(20.0, 30.0), 2)
            humidity = round(random.uniform(50.0, 90.0), 2)
            # moisture = 50.0  # Your desired moisture value
            # light = 700.0    # Your desired light value
            # temperature = 25.0 # Your desired temperature value
            # humidity = 60.0  # Your desired humidity value
            
            db_handler.insert_data(con, cur, moisture, light, temperature, humidity)
            print(f"Inserted: Moisture={moisture}, Light={light}, Temp={temperature}, Humidity={humidity}")
            time.sleep(0.1) # Small delay

        db_handler.close_database(con)
        print("Fake data population complete and database connection closed.")
    else:
        print("Error: Could not establish database connection.")

if __name__ == "__main__":
    populate_fake_data()
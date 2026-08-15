import time
import random
import hotkoffee as hk

# 1. ThingsBoard-style Auto-Detecting Live Table (starts with 0 initial columns/schema)
status_msg = hk.state("Initializing live MQTT sensor stream...")

def sensor_worker():
    time.sleep(1.0)
    status_msg.value = "Streaming JSON payload #1 (temp, humidity)"
    tbl.append({
        "timestamp": time.strftime("%H:%M:%S"),
        "temp": 22.4,
        "humidity": 45.0
    })

    time.sleep(1.5)
    status_msg.value = "Streaming JSON payload #2 (new field 'pressure' auto-added!)"
    tbl.append({
        "timestamp": time.strftime("%H:%M:%S"),
        "temp": 23.1,
        "humidity": 44.2,
        "pressure": 1013.2
    })

    time.sleep(1.5)
    status_msg.value = "Streaming JSON payload #3 (field 'humidity' omitted, graceful backfill)"
    tbl.append({
        "timestamp": time.strftime("%H:%M:%S"),
        "temp": 22.8,
        "pressure": 1012.9
    })

    # Continuous streaming loop
    while True:
        time.sleep(1.5)
        payload = {
            "timestamp": time.strftime("%H:%M:%S"),
            "temp": round(random.uniform(20.0, 26.0), 1),
            "humidity": round(random.uniform(40.0, 60.0), 1),
            "pressure": round(random.uniform(1008.0, 1020.0), 1),
            "co2_ppm": random.randint(400, 800) if random.random() > 0.5 else None # Evolving field
        }
        tbl.append(payload)
        status_msg.value = f"Appended telemetry record {payload['timestamp']}"

# 2. Build Dashboard Layout
with hk.card():
    hk.text('<div class="hk-title">ThingsBoard Auto-Schema Live Table</div>')
    hk.text('<div class="hk-subtitle">', status_msg, '</div>')
    hk.break_()

    # Table starts empty with zero columns — auto-detects and extends columns on the fly!
    tbl = hk.table(max_rows=10, editable=True)

# 3. Launch background worker thread
hk.run_background(sensor_worker)

if __name__ == "__main__":
    hk.run(open_browser=False)

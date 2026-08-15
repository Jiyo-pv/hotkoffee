import time
import random
import paho.mqtt.client as mqtt
import hotkoffee as hk

# 1. Declare Reactive States
status_state = hk.state("Connecting to MQTT broker...")
latest_value_state = hk.state("22.50")
chart_history_state = hk.state([20.0, 21.2, 22.0, 21.8, 23.5, 24.1, 23.9, 24.5])

def mqtt_worker():
    def on_connect(client, userdata, flags, rc, properties=None):
        if rc == 0:
            status_state.value = "HiveMQ Broker Connected (broker.hivemq.com)"
            client.subscribe("hotkoffee/telemetry/#")
        else:
            status_state.value = f"MQTT Status Code {rc}"

    def on_message(client, userdata, msg):
        try:
            val = float(msg.payload.decode())
            update_telemetry(val)
        except Exception:
            pass

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="hotkoffee_demo_client")
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect("broker.hivemq.com", 1883, 60)
        client.loop_start()
    except Exception:
        status_state.value = "Telemetry Stream (Local Broker fallback)"

    current_temp = 23.50
    while True:
        time.sleep(1.5)
        delta = random.uniform(-0.6, 0.7)
        current_temp = max(15.0, min(40.0, current_temp + delta))
        update_telemetry(round(current_temp, 2))

def update_telemetry(val: float):
    latest_value_state.value = f"{val:.2f}"
    history = list(chart_history_state.value)
    history.append(val)
    if len(history) > 20:
        history.pop(0)
    chart_history_state.value = history

# 2. Build Dashboard Layout
with hk.card():
    with hk.row():
        hk.text('<div class="hk-title">MQTT System Telemetry</div>')
        hk.text('<div class="hk-subtitle">', status_state, '</div>')
    
    hk.break_()
    
    with hk.row():
        hk.text('Current Temp: <span class="hk-mono" style="color: #3b82f6; font-weight: 600;">', latest_value_state, '°C</span>')
        def spike_sensor():
            update_telemetry(round(random.uniform(32.0, 38.0), 2))
        hk.button(" Trigger Thermal Spike", on_click=spike_sensor)

    hk.break_()
    
    hk.text('Real-time Temperature Trend:')
    hk.chart(chart_history_state, type="line", title="Core Sensor (°C)")

hk.run_background(mqtt_worker)

if __name__ == "__main__":
    hk.run(open_browser=False)

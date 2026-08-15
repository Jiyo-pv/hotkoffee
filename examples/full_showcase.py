import time
import random
import pandas as pd
import hotkoffee as hk

# 1. Reactive State Setup
username = hk.state("Alex")
counter = hk.state(0)
cpu_load = hk.state(35.0)
chart_history = hk.state([20, 28, 35, 42, 38, 50, 45, 62])
data_df = hk.state(pd.DataFrame([
    {"Sensor ID": "S-01", "Location": "Server Room", "Status": "Active", "Value": 22.4},
    {"Sensor ID": "S-02", "Location": "Cold Storage", "Status": "Active", "Value": -4.1},
    {"Sensor ID": "S-03", "Location": "Main Office", "Status": "Idle", "Value": 21.0}
]))
status_msg = hk.state("System ready. You can edit any input or table cell inline.")

# 2. Callbacks
def inc_counter():
    counter.value += 1
    status_msg.value = f"Counter updated to {counter.value}"

def background_metrics():
    curr = 35.0
    while True:
        time.sleep(1.5)
        curr = max(10.0, min(95.0, curr + random.uniform(-4, 5)))
        cpu_load.value = round(curr, 1)
        
        hist = list(chart_history.value) + [round(curr, 1)]
        if len(hist) > 15:
            hist.pop(0)
        chart_history.value = hist

# 3. Clean SaaS Layout
with hk.card():
    with hk.row():
        hk.text('<div class="hk-title">HotKoffee Control Panel</div>')
        hk.text('<div class="hk-subtitle">Status: Online</div>')

    hk.break_()

    # Section 1: Inputs & Counter
    with hk.grid(columns=2):
        with hk.card():
            hk.text('<div class="hk-title" style="font-size: 0.95rem;">Profile Setting</div>')
            hk.text('Current Name: <b>', username, '</b>')
            hk.input(username, placeholder="Type your name...")

        with hk.card():
            hk.text('<div class="hk-title" style="font-size: 0.95rem;">Counter Widget</div>')
            hk.text('Count Value: <span class="hk-mono" style="color: #3b82f6; font-weight: 600;">', counter, '</span>')
            hk.button("Increment Counter", on_click=inc_counter)

    hk.break_()

    # Section 2: Chart & Editable Table
    with hk.grid(columns=2):
        with hk.card():
            hk.text('<div class="hk-title" style="font-size: 0.95rem;">System Load Trend</div>')
            hk.text('Current Load: <span class="hk-mono">', cpu_load, '%</span>')
            hk.chart(chart_history, type="line", title="CPU Usage %")

        with hk.card():
            hk.text('<div class="hk-title" style="font-size: 0.95rem;">Live Sensor Table (Click cell to edit)</div>')
            hk.table(data_df, editable=True)

    hk.break_()
    hk.text('<div class="hk-subtitle">Status: ', status_msg, '</div>')

hk.run_background(background_metrics)

if __name__ == "__main__":
    hk.run(open_browser=False)

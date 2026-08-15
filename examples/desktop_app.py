import hotkoffee as hk

# 1. Reactive state setup
count = hk.state(0)
username = hk.state("Developer")

def inc():
    count.value += 1

# 2. Native Desktop UI Layout
with hk.card():
    hk.text(" HotKoffee Native Desktop Application")
    hk.text("User Profile: <b>", username, "</b>")
    hk.input(username, placeholder="Type your name...")
    
    hk.break_()
    
    hk.text("Reactive Click Count: <b style='color: #3b82f6;'>", count, "</b>")
    hk.button(" Click to Increment", on_click=inc)

hk.set_config("table:#141417,text:#d7d7e5,chart:#b5bdc9,button:#3b82f6,input:#3b82f6,body:#1cb54a,radius:rounded")
hk.run(desktop=True)

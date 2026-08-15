import hotkoffee as hk
import pandas as pd

def test_phase3_widgets():
    hk.get_app().reset()

    # 1. State setup
    name = hk.state("World")
    count = hk.state(0)
    chart_data = hk.state([10, 20, 30])
    df = pd.DataFrame({"Name": ["Alice", "Bob"], "Score": [90, 85]})
    tbl_state = hk.state(df)

    # 2. Instantiate widgets
    t = hk.text(name)
    b = hk.button("Click me", on_click=lambda: setattr(count, 'value', count.value + 1))
    i = hk.input(name)
    c = hk.chart(chart_data)
    tbl = hk.table(tbl_state)
    img = hk.image("https://example.com/logo.png")

    # 3. Check rendering
    html_out = hk.get_app().render_full_app()
    assert "World" in html_out
    assert "Click me" in html_out
    assert "Alice" in html_out
    assert "https://example.com/logo.png" in html_out

    # 4. Check button trigger
    b.handle_event("click")
    assert count.value == 1

    # 5. Check input trigger
    i.handle_event("input", {"value": "HotKoffee"})
    assert name.value == "HotKoffee"

    print("Phase 3 widgets test PASSED!")

if __name__ == "__main__":
    test_phase3_widgets()

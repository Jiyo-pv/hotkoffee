import pandas as pd
import hotkoffee as hk

def test_interactive_clicks():
    hk.get_app().reset()

    # 1. State setup
    count = hk.state(0)
    btn = hk.button("Increment", on_click=lambda: setattr(count, 'value', count.value + 1))
    txt = hk.text("Value:", count)

    # 2. Simulate button click event from WebSocket
    btn.handle_event("click")
    assert count.value == 1

    # 3. Table setup
    df = pd.DataFrame([{"A": "1", "B": "2"}])
    tbl_state = hk.state(df)
    tbl = hk.table(tbl_state, editable=True)

    # 4. Simulate add_row event from WebSocket
    tbl.handle_event("add_row")
    assert len(tbl_state.value) == 2

    # 5. Simulate delete_row event from WebSocket
    tbl.handle_event("delete_row")
    assert len(tbl_state.value) == 1

    print("Interactive clicks test PASSED!")

if __name__ == "__main__":
    test_interactive_clicks()

import hotkoffee as hk

def test_tuple_state_binding():
    hk.get_app().reset()

    count = hk.state(0)
    txt = hk.text("Count Value:", count)

    assert "Count Value: 0" in txt.render_html()

    # Trigger count increment
    count.value += 1
    assert "Count Value: 1" in txt.render_html()

    count.value += 5
    assert "Count Value: 6" in txt.render_html()

    print("Tuple state binding test PASSED!")

if __name__ == "__main__":
    test_tuple_state_binding()

import hotkoffee as hk

def test_checkbox_input_updates_bool_state():
    hk.get_app().reset()

    enabled = hk.state(False)
    widget = hk.input(enabled, type="checkbox")

    widget.handle_event("change", {"checked": True})

    assert enabled.value is True
    assert 'type="checkbox"' in widget.render_html()
    assert "checked" in widget.render_html()

def test_color_input_updates_hex_state_and_accepts_colour_alias():
    hk.get_app().reset()

    accent = hk.state("#3b82f6")
    widget = hk.input(accent, type="colour")

    widget.handle_event("input", {"value": "#ff0000"})

    assert accent.value == "#ff0000"
    assert 'type="color"' in widget.render_html()

if __name__ == "__main__":
    test_checkbox_input_updates_bool_state()
    test_color_input_updates_hex_state_and_accepts_colour_alias()

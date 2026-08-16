import hotkoffee as hk


def test_metric_widget_renders_title_and_reactive_value():
    hk.get_app().reset()
    temperature = hk.state(68)
    metric = hk.metric("Temperature", temperature)

    html = hk.get_app().render_full_app()
    assert "Temperature" in html
    assert "68" in html
    assert metric.id in html


def test_status_widget_renders_active_inactive_state_from_bool():
    hk.get_app().reset()
    online = hk.state(True)
    status = hk.status("Service", online)

    html = hk.get_app().render_full_app()
    assert "Service" in html
    assert "Active" in html
    assert status.id in html

    online.value = False
    html = hk.get_app().render_full_app()
    assert "Inactive" in html
    assert "Active" not in html


if __name__ == "__main__":
    test_metric_widget_renders_title_and_reactive_value()
    test_status_widget_renders_active_inactive_state_from_bool()

import hotkoffee as hk
from hotkoffee.renderers.web.server import create_fastapi_app

def test_examples_run():
    # 1. Test MQTT dashboard setup
    hk.get_app().reset()
    import examples.mqtt_dashboard
    app1 = create_fastapi_app()
    html1 = hk.get_app().render_full_app()
    assert "MQTT System Telemetry" in html1

    # 2. Test CSV editor setup
    hk.get_app().reset()
    import examples.csv_editor
    app2 = create_fastapi_app()
    html2 = hk.get_app().render_full_app()
    assert "CSV Inventory Manager" in html2

    print("Examples test PASSED!")

if __name__ == "__main__":
    test_examples_run()

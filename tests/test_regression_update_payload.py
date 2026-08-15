import hotkoffee as hk

def test_regression_update_payload_shape():
    hk.get_app().reset()

    # 1. Initialize reactive state and text widget
    val_state = hk.state("Initial Value")
    txt = hk.text("Current:", val_state)

    # 2. Verify initial payload shape
    initial_payload = txt.get_update_payload()
    assert initial_payload.get("type") == "update", f"Expected type 'update', got {initial_payload.get('type')}"
    assert "payload" in initial_payload
    assert initial_payload["payload"]["id"] == txt.id
    assert "Initial Value" in initial_payload["payload"]["html"]

    # 3. Update reactive state value
    val_state.value = "Updated Value 123"

    # 4. Verify updated payload shape & content
    updated_payload = txt.get_update_payload()
    assert updated_payload.get("type") == "update"
    assert updated_payload["payload"]["id"] == txt.id
    assert "Updated Value 123" in updated_payload["payload"]["html"]

    print("Regression update payload shape test PASSED!")

if __name__ == "__main__":
    test_regression_update_payload_shape()

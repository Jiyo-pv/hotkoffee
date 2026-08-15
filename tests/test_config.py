import hotkoffee as hk
from hotkoffee.core.config import darken_hex

def rendered_css():
    return hk.get_app().render_full_app()

def test_config_round_trip():
    hk.get_app().reset()
    hk.set_config(
        "table:#1a1a1c,text:#e8ecf3,chart:#5b9dfc,"
        "button:#5b9dfc,button_hover:#4a8ae8,input:#5b9dfc,"
        "body:#0a0e14,radius:sharp"
    )

    html = rendered_css()
    assert "--hk-table-color:#1a1a1c" in html
    assert "--hk-text-color:#e8ecf3" in html
    assert "--hk-chart-color:#5b9dfc" in html
    assert "--hk-button-color:#5b9dfc" in html
    assert "--hk-button-hover-color:#4a8ae8" in html
    assert "--hk-input-color:#5b9dfc" in html
    assert "--hk-body-color:#0a0e14" in html
    assert "--hk-radius:0px" in html

def test_config_omitted_fields_fallback():
    hk.get_app().reset()
    hk.set_config("button:#5b9dfc")

    html = rendered_css()
    assert f"--hk-button-hover-color:{darken_hex('#5b9dfc')}" in html
    assert "--hk-radius:10px" in html
    assert "--hk-text-color:#f4f4f5" in html

def test_config_malformed_input_keeps_valid_entries():
    hk.get_app().reset()
    hk.set_config("text:#ffffff,button:not-a-color,unknown:#123456,radius:sideways")

    html = rendered_css()
    assert "--hk-text-color:#ffffff" in html
    assert "--hk-button-color:#3b82f6" in html
    assert "--hk-radius:10px" in html

if __name__ == "__main__":
    test_config_round_trip()
    test_config_omitted_fields_fallback()
    test_config_malformed_input_keeps_valid_entries()

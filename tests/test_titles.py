import hotkoffee as hk

def test_default_root_title():
    hk.get_app().reset()

    hk.text("Body")

    html = hk.get_app().render_full_app()
    assert "Home Dashboard" in html
    assert html.index("Home Dashboard") < html.index("Body")

def test_root_title_replaces_previous_title():
    hk.get_app().reset()

    hk.title("Old Title")
    hk.text("Body")
    hk.title("Main Title")

    html = hk.get_app().render_full_app()
    assert "Main Title" in html
    assert "Old Title" not in html
    assert html.index("Main Title") < html.index("Body")

def test_supported_container_titles():
    hk.get_app().reset()

    with hk.card("Sales Overview"):
        hk.text("Today: 120 orders")

    with hk.column("Controls"):
        hk.text("Input Area")

    with hk.grid("Metrics", columns=2):
        hk.text("Revenue")
        hk.text("Orders")

    with hk.row():
        hk.text("Plain Row")

    html = hk.get_app().render_full_app()
    assert "Sales Overview" in html
    assert "Controls" in html
    assert "Metrics" in html
    assert "Plain Row" in html
    assert "hk-row" in html

if __name__ == "__main__":
    test_default_root_title()
    test_root_title_replaces_previous_title()
    test_supported_container_titles()

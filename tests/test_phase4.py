import hotkoffee as hk

def test_phase4_layouts():
    hk.get_app().reset()

    with hk.card():
        hk.text("Card Title")
        with hk.row():
            hk.button("Btn 1")
            hk.button("Btn 2")
        hk.break_()
        with hk.grid(columns=3):
            hk.text("Col 1")
            hk.text("Col 2")
            hk.text("Col 3")

    html = hk.get_app().render_full_app()

    assert "hk-card" in html
    assert "hk-row" in html
    assert "hk-grid" in html
    assert "grid-template-columns: repeat(3, 1fr)" in html
    assert "hk-divider" in html
    assert "Card Title" in html

    print("Phase 4 layout test PASSED!")

if __name__ == "__main__":
    test_phase4_layouts()

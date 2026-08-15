from hotkoffee.renderers.web.server import create_fastapi_app
from hotkoffee.core.app import get_app

def test_phase2():
    app = create_fastapi_app()
    assert app is not None
    html = get_app().render_full_app()
    assert isinstance(html, str)
    print("Phase 2 test PASSED!")

if __name__ == "__main__":
    test_phase2()

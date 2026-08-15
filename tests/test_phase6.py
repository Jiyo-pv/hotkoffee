import hotkoffee as hk
import webview

def test_phase6_desktop():
    # Verify desktop module imports and pywebview integration
    from hotkoffee.renderers.web.desktop import run_desktop
    assert callable(run_desktop)
    print("Phase 6 Desktop wrapper test PASSED!")

if __name__ == "__main__":
    test_phase6_desktop()

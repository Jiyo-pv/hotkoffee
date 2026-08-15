import socket
from hotkoffee.renderers.web.server import find_free_port

def test_auto_port_fallback():
    # 1. Test free port selection
    port1 = find_free_port("127.0.0.1", start_port=8000)
    assert port1 >= 8000

    # 2. Bind a dummy socket to port 8000 and verify auto fallback to next port
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as dummy:
        try:
            dummy.bind(("127.0.0.1", 8000))
            dummy.listen(1)

            fallback_port = find_free_port("127.0.0.1", start_port=8000)
            assert fallback_port != 8000, "Expected fallback_port to skip bound port 8000"
            assert fallback_port > 8000, f"Expected port > 8000, got {fallback_port}"
        except OSError:
            # Port 8000 already bound by background process
            fallback_port = find_free_port("127.0.0.1", start_port=8000)
            assert fallback_port >= 8000

    print("Auto free-port fallback test PASSED!")

if __name__ == "__main__":
    test_auto_port_fallback()

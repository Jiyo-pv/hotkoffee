import threading
import time
import uvicorn
from hotkoffee.core.app import get_app

def run_desktop(host: str = "127.0.0.1", port: int = 8000, title: str = "HotKoffee Dashboard"):
    """Launch the current dashboard in a native desktop window.

    Args:
        host: Host interface used by the FastAPI server.
        port: Port used by the local dashboard server.
        title: Window title displayed by pywebview.

    Raises:
        ImportError: If pywebview is not installed.
    """
    try:
        import webview
    except ImportError:
        raise ImportError("pywebview is required for desktop mode. Please install it using `pip install pywebview`.")

    from hotkoffee.renderers.web.server import create_fastapi_app
    app = create_fastapi_app()

    config = uvicorn.Config(app, host=host, port=port, log_level="error")
    server = uvicorn.Server(config)

    server_thread = threading.Thread(target=server.run, daemon=True)
    server_thread.start()

    time.sleep(0.5)

    url = f"http://{host}:{port}"
    print(f"[HotKoffee] Desktop launching at {url}")
    webview.create_window(title, url, width=1024, height=768)
    webview.start()

import os
import asyncio
import json
import socket
import threading
import time
import webbrowser
from typing import Set, Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from hotkoffee.core.app import get_app

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

def find_free_port(host: str = "127.0.0.1", start_port: int = 8000, max_attempts: int = 10) -> int:
    """Return the first available port starting from the requested base port.

    Args:
        host: Interface to test for binding.
        start_port: First port to attempt.
        max_attempts: Number of ports to scan.

    Returns:
        The first free port found, otherwise the requested start port.
    """
    for port in range(start_port, start_port + max_attempts):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind((host, port))
                return port
        except OSError:
            continue
    return start_port

def create_fastapi_app() -> FastAPI:
    """Create the FastAPI app, static asset mount, and WebSocket bridge.

    Returns:
        A configured FastAPI application serving the dashboard shell and client
        updates.
    """
    app = FastAPI(title="HotKoffee Web Server")
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    active_websockets: Set[WebSocket] = set()

    async def broadcast_payload(payload: dict):
        """Send a serialized payload to every connected browser client.

        Args:
            payload: JSON-serializable update payload.
        """
        if not active_websockets:
            return
        msg_str = json.dumps(payload)
        disconnected = set()
        for ws in list(active_websockets):
            try:
                await ws.send_text(msg_str)
            except Exception:
                disconnected.add(ws)
        if disconnected:
            active_websockets.difference_update(disconnected)

    def on_app_update(payload: dict):
        """Schedule a browser update when the app emits a component update.

        Args:
            payload: Update payload returned by a component.
        """
        try:
            try:
                loop = asyncio.get_running_loop()
                if loop and loop.is_running():
                    loop.create_task(broadcast_payload(payload))
                    return
            except RuntimeError:
                pass

            main_loop = get_app().loop
            if main_loop and main_loop.is_running():
                asyncio.run_coroutine_threadsafe(broadcast_payload(payload), main_loop)
        except Exception as e:
            print(f"[HotKoffee WS Broadcast Error] {e}")

    get_app().register_update_listener(on_app_update)

    @app.get("/", response_class=HTMLResponse)
    async def index():
        """Serve the HTML shell with the rendered HotKoffee dashboard body."""
        get_app().loop = asyncio.get_running_loop()
        index_path = os.path.join(STATIC_DIR, "index.html")
        with open(index_path, "r", encoding="utf-8") as f:
            template = f.read()

        rendered_body = get_app().render_full_app()
        full_html = template.replace("<!-- APP_CONTENT -->", rendered_body)
        return full_html

    @app.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket):
        """Handle browser event messages for widget interaction."""
        await websocket.accept()
        active_websockets.add(websocket)
        get_app().loop = asyncio.get_running_loop()
        try:
            while True:
                data_str = await websocket.receive_text()
                try:
                    data = json.loads(data_str)
                    event_type = data.get("event")
                    comp_id = data.get("id")
                    extra_data = data.get("data")
                    if event_type and comp_id:
                        get_app().dispatch_event(event_type, comp_id, extra_data)
                except Exception as ex:
                    print(f"[HotKoffee Event Dispatch Error] {ex}")
        except WebSocketDisconnect:
            active_websockets.discard(websocket)

    return app

def run(
    host: str = "127.0.0.1",
    port: Optional[int] = None,
    desktop: bool = False,
    reload: bool = False,
    open_browser: bool = True,
    config: bool = False
):
    """
    Launches the HotKoffee application server.

    Args:
        host (str): Network interface to bind (default '127.0.0.1' for localhost-only).
            Use '0.0.0.0' to expose on the local network.
        port (int, optional): Port to bind (default 8000). If occupied, the next free
            port in the range 8000–8010 is automatically selected.
        desktop (bool): If True, wraps the interface in a native pywebview desktop window
            instead of opening a browser tab. Requires `pip install pywebview`.
        reload (bool): If True, enables Uvicorn hot-reload for development.
            Browser auto-open is suppressed when reload=True.
        open_browser (bool): If True (default), automatically opens the default web
            browser to the running server URL ~0.6 s after startup.
            Pass False for headless / CI / server deployments.

    Note:
        The actual bound URL is always printed:
            [HotKoffee] Running at http://127.0.0.1:<port>

    Example:
        # Zero-config (opens browser automatically)
        hk.run()

        # Custom port, no browser
        hk.run(port=9000, open_browser=False)

        # LAN-accessible server
        hk.run(host="0.0.0.0", port=8080, open_browser=False)

        # Native desktop window
        hk.run(desktop=True)

        # Dev mode with hot-reload
        hk.run(reload=True)
    """
    if config:
        from hotkoffee.theme_builder import build_theme_builder
        build_theme_builder()

    requested_port = port if port is not None else 8000
    actual_port = find_free_port(host, requested_port)

    if desktop:
        from hotkoffee.renderers.web.desktop import run_desktop
        run_desktop(host=host, port=actual_port)
    else:
        app = create_fastapi_app()
        url = f"http://{host}:{actual_port}"
        print(f"[HotKoffee] Running at {url}")

        if open_browser and not reload:
            def _open_browser_thread():
                """Opens the server URL shortly after startup."""
                time.sleep(0.6)
                try:
                    webbrowser.open(url)
                except Exception:
                    pass
            threading.Thread(target=_open_browser_thread, daemon=True).start()

        if reload:
            uvicorn.run("hotkoffee.renderers.web.server:create_fastapi_app", host=host, port=actual_port, reload=True, factory=True, log_level="info")
        else:
            uvicorn.run(app, host=host, port=actual_port, log_level="info")

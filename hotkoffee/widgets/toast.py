import html
import uuid
from typing import Any

def toast(message: Any, type: str = "info", duration: int = 4000) -> None:
    """
    Shows a transient toast message in the browser, independent of the
    normal layout tree. Call it from anywhere — a button callback, a
    background thread, a table event — and it appears immediately.
    """
    from hotkoffee.core.app import get_app

    payload = {
        "type": "toast",
        "payload": {
            "id": f"hk_toast_{uuid.uuid4().hex[:8]}",
            "message": html.escape(str(message)),
            "level": type if type in ("info", "success", "warning", "error") else "info",
            "duration": max(0, int(duration)),
        },
    }
    get_app().broadcast_update(payload)
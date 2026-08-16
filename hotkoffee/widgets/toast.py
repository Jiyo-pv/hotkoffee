import html
import uuid
from typing import Any

def toast(message: Any, type: str = "info", duration: int = 4000) -> None:
    """Display a transient toast notification in the browser.

    Args:
        message: Message content to display.
        type: Toast variant: info, success, warning, or error.
        duration: Duration in milliseconds before the toast is dismissed.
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
import html
import uuid
from typing import Any

def toast(message: Any, type: str = "info", duration: int = 4000) -> None:
    """Emit a toast notification action.

    Function type:
        Action helper (not a persistent widget object).

    Accepted options:
        message: Text content shown in the toast.
        type: ``info``, ``success``, ``warning``, or ``error``.
        duration: Milliseconds before auto-dismiss.

    Returns:
        None. Sends a browser update payload immediately.

    Example:
        hk.toast("Saved successfully", type="success", duration=2500)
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
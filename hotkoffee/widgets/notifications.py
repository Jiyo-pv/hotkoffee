from typing import Any, List, Dict
import html
import time
import uuid
from hotkoffee.core.component import Component
from hotkoffee.core.state import State


class NotificationsWidget(Component):
    """Bell-style notification panel for dashboard alerts and status messages.

    This widget stores notifications in a reactive list and shows a badge count
    whenever one or more entries are active. It is useful for background events,
    save confirmations, warnings, and user feedback.
    """

    def __init__(self, **kwargs):
        """Create a notifications widget bound to a reactive message list."""
        self._items: State = State([])
        super().__init__(self._items, register=True, **kwargs)

    def add(self, message: Any, level: str = "info") -> None:
        """Add a notification to the panel.

        Args:
            message: Message text to display.
            level: Notification severity: info, success, warning, or error.
        """
        entry: Dict[str, Any] = {
            "id": f"hk_notif_{uuid.uuid4().hex[:8]}",
            "message": str(message),
            "level": level if level in ("info", "success", "warning", "error") else "info",
            "ts": time.time(),
        }
        self._items.value = [entry] + list(self._items.value)

    def dismiss(self, notif_id: str) -> None:
        """Remove a notification by ID."""
        self._items.value = [n for n in self._items.value if n["id"] != notif_id]

    def clear(self) -> None:
        """Remove all notifications from the panel."""
        self._items.value = []

    def handle_event(self, event_type: str, data: Any = None) -> None:
        """Handle notification actions triggered from the browser."""
        if event_type == "dismiss_notification" and data:
            notif_id = data.get("id")
            if notif_id:
                self.dismiss(notif_id)
        elif event_type == "clear_notifications":
            self.clear()

    def render_html(self) -> str:
        """Render the notification bell and dropdown panel."""
        items: List[Dict[str, Any]] = list(self._items.value)
        count = len(items)
        badge_html = f'<span class="hk-notif-badge">{count if count < 100 else "99+"}</span>' if count else ""

        if items:
            rows = []
            for entry in items:
                msg = html.escape(entry["message"])
                level = html.escape(entry["level"])
                rows.append(
                    f'<div class="hk-notif-item hk-notif-{level}" data-notif-id="{entry["id"]}">'
                    f'<span class="hk-notif-text">{msg}</span>'
                    f'<button class="hk-notif-dismiss" data-notif-id="{entry["id"]}" '
                    f'aria-label="Dismiss">&times;</button>'
                    f'</div>'
                )
            list_html = "".join(rows)
            footer_html = f'<button class="hk-notif-clear-all" data-notif-widget-id="{self.id}">Clear all</button>'
        else:
            list_html = '<div class="hk-notif-empty">No notifications</div>'
            footer_html = ""

        bell_svg = (
            '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/>'
            '<path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>'
            '</svg>'
        )
        return (
            f'<div id="{self.id}" class="hk-widget hk-notifications" data-notif-widget-id="{self.id}">'
            f'<button class="hk-notif-bell" data-notif-widget-id="{self.id}" aria-label="Notifications">'
            f'{bell_svg}{badge_html}</button>'
            f'<div class="hk-notif-panel">{list_html}{footer_html}</div>'
            f'</div>'
        )


def notifications(**kwargs) -> NotificationsWidget:
    """Create a notification bell with a reactive alert panel.

    Use this for save confirmations, warnings, and other background events that
    should accumulate in a dropdown panel. Call ``.add()`` to insert a message,
    ``.dismiss()`` to remove one, or ``.clear()`` to reset the list.

    Returns:
        A ``NotificationsWidget`` instance that supports ``.add()``,
        ``.dismiss()``, and ``.clear()``.

    Example:
        bell = hk.notifications()
        bell.add("Upload finished", level="success")
    """
    return NotificationsWidget(**kwargs)
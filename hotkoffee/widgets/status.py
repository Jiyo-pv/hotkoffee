from typing import Any

from hotkoffee.core.component import Component
from hotkoffee.core.state import State


class StatusCardWidget(Component):
    """Boolean status indicator for a service, device, or system flag.

    The widget renders as an Active/Inactive card with a colored indicator.
    It is useful for showing whether a worker, connection, or sensor is healthy.
    """

    def __init__(self, title: Any = "Status", value: Any = True, **kwargs):
        """Create a status card.

        Args:
            title: Label shown above the status indicator.
            value: Boolean-like value that resolves to Active or Inactive.
            **kwargs: Extra component options.
        """
        self.title = title
        super().__init__(value, **kwargs)

    def _resolve_title(self) -> str:
        val = self.title
        if isinstance(val, State):
            return str(val.value)
        if callable(val):
            return str(val())
        return str(val or "")

    def _status_text(self) -> str:
        """Resolve the current status text from the current value."""
        value = self.get_current_value()
        if isinstance(value, State):
            value = value.value
        return "Active" if bool(value) else "Inactive"

    def render_html(self) -> str:
        """Render the status indicator as a dashboard card."""
        title = self._resolve_title()
        status = self._status_text()
        state_class = "active" if status == "Active" else "inactive"
        return (
            f'<div id="{self.id}" class="hk-widget hk-status-card {state_class}">'
            f'<div class="hk-status-title">{title}</div>'
            f'<div class="hk-status-row">'
            f'<span class="hk-status-dot"></span>'
            f'<span class="hk-status-text">{status}</span>'
            f'</div>'
            f'</div>'
        )


def status(title: Any = "Status", value: Any = True, **kwargs) -> StatusCardWidget:
    """Create a status widget.

    Widget:
        StatusCardWidget (Active/Inactive indicator card).

    Accepted values:
        title may be raw/``State``/callable.
        value is treated as boolean-like (truthy => Active, falsy => Inactive).

    Common options:
        title: Label shown above the status text.
        value: State or raw value that drives card status.

    Returns:
        StatusCardWidget: Registered status card component.

    Example:
        online = hk.state(True)
        hk.status("Service", online)
    """
    return StatusCardWidget(title, value, **kwargs)

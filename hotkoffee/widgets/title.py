from typing import Any
import html
from hotkoffee.core.component import Component
from hotkoffee.core.state import State

class TitleWidget(Component):
    """Root title component displayed at the top of the dashboard.

    Only one title is active at a time; creating a new title replaces the current
    one for the app.
    """

    def __init__(self, value: Any = "", **kwargs):
        """Create the app title component and register it as the page title."""
        super().__init__(value, register=False, **kwargs)
        from hotkoffee.core.app import get_app
        get_app().set_title(self)

    def get_current_value(self) -> str:
        """Resolve the title from raw, state, or callable values."""
        val = self.raw_value
        if isinstance(val, State):
            return str(val.value)
        if callable(val):
            return str(val())
        return str(val or "")

    def render_html(self) -> str:
        """Render the title as browser HTML."""
        content = html.escape(self.get_current_value())
        return f'<div id="{self.id}" class="hk-widget hk-title hk-root-title">{content}</div>'

def title(value: Any = "", **kwargs) -> TitleWidget:
    """Create or replace the root title widget.

    Widget:
        TitleWidget (single page title at the top of the app).

    Behavior:
        Calling ``hk.title(...)`` again replaces the previous app title.

    Accepted values:
        value may be plain text, a ``State``, or a callable.

    Returns:
        TitleWidget: The active title component.

    Example:
        hk.title("Sales Dashboard")
        hk.title(hk.state("Live Overview"))
    """
    return TitleWidget(value, **kwargs)

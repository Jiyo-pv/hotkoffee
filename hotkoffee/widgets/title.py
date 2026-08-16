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
    """Set the application title shown at the top of the dashboard.

    Calling ``hk.title(...)`` again replaces the previous title.

    Args:
        value: Title text or a reactive value that should be rendered.
        **kwargs: Additional component options.

    Example:
        hk.title("Sales Dashboard")
        hk.title(hk.state("Live Overview"))
    """
    return TitleWidget(value, **kwargs)

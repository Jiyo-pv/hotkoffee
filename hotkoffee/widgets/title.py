from typing import Any
import html
from hotkoffee.core.component import Component
from hotkoffee.core.state import State

class TitleWidget(Component):
    """Single root title component for the app."""

    def __init__(self, value: Any = "", **kwargs):
        """Creates and registers the app's root title component."""
        super().__init__(value, register=False, **kwargs)
        from hotkoffee.core.app import get_app
        get_app().set_title(self)

    def get_current_value(self) -> str:
        """Resolves the title from raw, State, or callable values."""
        val = self.raw_value
        if isinstance(val, State):
            return str(val.value)
        if callable(val):
            return str(val())
        return str(val or "")

    def render_html(self) -> str:
        """Renders the title as browser HTML."""
        content = html.escape(self.get_current_value())
        return f'<div id="{self.id}" class="hk-widget hk-title hk-root-title">{content}</div>'

def title(value: Any = "", **kwargs) -> TitleWidget:
    """
    Sets the app's single root title. Calling hk.title again replaces the previous title.

    Example:
        hk.title("Sales Dashboard")
    """
    return TitleWidget(value, **kwargs)

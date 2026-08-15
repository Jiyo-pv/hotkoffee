from typing import Any
import html
from hotkoffee.core.component import Component
from hotkoffee.core.state import State

class TextWidget(Component):
    """Component for displaying text, HTML snippets, and reactive values."""
    
    def get_current_value(self) -> str:
        """Resolves text from raw, State, callable, or tuple/list values."""
        if isinstance(self.raw_value, (list, tuple)):
            parts = []
            for item in self.raw_value:
                if isinstance(item, State):
                    parts.append(str(item.value))
                elif callable(item):
                    parts.append(str(item()))
                else:
                    parts.append(str(item))
            return " ".join(parts)
        val = self.raw_value
        if isinstance(val, State):
            return str(val.value)
        elif callable(val):
            return str(val())
        return str(val or "")

    def render_html(self) -> str:
        """Renders the text widget as browser HTML."""
        val = self.get_current_value()
        allow_raw = self.kwargs.get("raw", True)
        if allow_raw or ("<" in val and ">" in val):
            content = val.replace("\n", "<br/>")
        else:
            content = html.escape(val).replace("\n", "<br/>")
        return f'<div id="{self.id}" class="hk-widget hk-text">{content}</div>'

def text(*args: Any, **kwargs) -> TextWidget:
    """
    Displays text, reactive state variables, or HTML snippets in a formatted widget.

    Args:
        *args: Text strings, reactive hk.state() variables, or callables.
            Multiple positional arguments are joined with spaces (like print()).
        **kwargs: Optional styling or component arguments (e.g. raw=True).

    Returns:
        TextWidget: Registered text component instance.

    Example:
        hk.text("Current Count:", count_state)
        hk.text("Hello World!")
    """
    if len(args) == 1:
        val = args[0]
    elif len(args) > 1:
        val = args
    else:
        val = ""
    return TextWidget(val, **kwargs)

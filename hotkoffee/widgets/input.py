from typing import Any, Callable, Optional
import html
from hotkoffee.core.component import Component
from hotkoffee.core.state import State

def _normalize_input_type(input_type: Any) -> str:
    """Returns a browser input type, accepting British spelling for color."""
    normalized = str(input_type or "text").lower()
    return "color" if normalized == "colour" else normalized

class InputWidget(Component):
    """Component for two-way bound HTML input elements."""

    def __init__(self, value: Any = None, on_change: Optional[Callable[[Any], None]] = None, **kwargs):
        """Creates an input widget bound to a value or State."""
        self.on_change = on_change
        super().__init__(value, **kwargs)

    def handle_event(self, event_type: str, data: Any = None) -> None:
        """Applies browser input events to the bound value and optional callback."""
        if event_type in ("input", "change") and data:
            input_type = _normalize_input_type(self.kwargs.get("type", "text"))
            new_val = bool(data.get("checked")) if input_type == "checkbox" else data.get("value", "")
            if isinstance(self.raw_value, State):
                self.raw_value.value = new_val
            if self.on_change:
                self.on_change(new_val)

    def render_html(self) -> str:
        """Renders the input as browser HTML."""
        input_type = html.escape(_normalize_input_type(self.kwargs.get("type", "text")))
        current_val = html.escape(str(self.get_current_value() or ""))
        placeholder = html.escape(self.kwargs.get("placeholder", ""))
        if input_type == "checkbox":
            checked = " checked" if bool(self.get_current_value()) else ""
            return f'<input id="{self.id}" class="hk-widget hk-input hk-checkbox" type="checkbox"{checked} />'
        readonly = " readonly" if self.kwargs.get("readonly") else ""
        return f'<input id="{self.id}" class="hk-widget hk-input" type="{input_type}" value="{current_val}" placeholder="{placeholder}"{readonly} />'

def input(value: Any = None, on_change: Optional[Callable[[Any], None]] = None, **kwargs) -> InputWidget:
    """
    Renders an input with automatic two-way binding to an hk.state() variable.

    Args:
        value: Reactive hk.state() variable to bind (recommended), or an initial raw value.
        on_change (Callable, optional): Callback called with the updated value.
        type (str, optional): HTML input type, such as "text", "number", "checkbox",
            "color", or "colour". Checkbox inputs update the state with a bool.
        placeholder (str, optional): Grey placeholder text shown when the input is empty.
        readonly (bool, optional): If True, renders a read-only input.
        **kwargs: Additional component keyword arguments.

    Returns:
        InputWidget: Registered input component instance (auto-added to current layout).

    Note:
        Every text/color input edit immediately updates state.value server-side.
        Any widget bound to the same state re-renders live.

    Example:
        name = hk.state("World")
        hk.input(name, placeholder="Enter your name...")
        hk.text("Hello, ", name, "!")   # updates live as you type

        enabled = hk.state(False)
        hk.input(enabled, type="checkbox")

        accent = hk.state("#3b82f6")
        hk.input(accent, type="color")
    """
    return InputWidget(value, on_change=on_change, **kwargs)

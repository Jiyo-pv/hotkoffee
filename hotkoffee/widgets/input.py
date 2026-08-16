from typing import Any, Callable, Optional
import html
from hotkoffee.core.component import Component
from hotkoffee.core.state import State

def _normalize_input_type(input_type: Any) -> str:
    """Returns a browser input type, accepting British spelling for color."""
    normalized = str(input_type or "text").lower()
    return "color" if normalized == "colour" else normalized

class InputWidget(Component):
    """Text, number, checkbox, or color input bound to a value.

    The widget updates a bound reactive state on input/change events and can
    optionally call a callback with the new value.
    """

    def __init__(self, value: Any = None, on_change: Optional[Callable[[Any], None]] = None, **kwargs):
        """Create an input bound to a state or initial value.

        Args:
            value: State or raw value assigned to the input.
            on_change: Optional callback called with the new value after edit.
            **kwargs: HTML options such as type, placeholder, and readonly.
        """
        self.on_change = on_change
        super().__init__(value, **kwargs)

    def handle_event(self, event_type: str, data: Any = None) -> None:
        """Apply a browser input event to the bound state.

        Args:
            event_type: Browser event name, usually "input" or "change".
            data: Event payload containing the edited value.
        """
        if event_type in ("input", "change") and data:
            input_type = _normalize_input_type(self.kwargs.get("type", "text"))
            new_val = bool(data.get("checked")) if input_type == "checkbox" else data.get("value", "")
            if isinstance(self.raw_value, State):
                self.raw_value.value = new_val
            if self.on_change:
                self.on_change(new_val)

    def render_html(self) -> str:
        """Render the input element as HTML."""
        input_type = html.escape(_normalize_input_type(self.kwargs.get("type", "text")))
        current_val = html.escape(str(self.get_current_value() or ""))
        placeholder = html.escape(self.kwargs.get("placeholder", ""))
        if input_type == "checkbox":
            checked = " checked" if bool(self.get_current_value()) else ""
            return f'<input id="{self.id}" class="hk-widget hk-input hk-checkbox" type="checkbox"{checked} />'
        readonly = " readonly" if self.kwargs.get("readonly") else ""
        return f'<input id="{self.id}" class="hk-widget hk-input" type="{input_type}" value="{current_val}" placeholder="{placeholder}"{readonly} />'

def input(value: Any = None, on_change: Optional[Callable[[Any], None]] = None, **kwargs) -> InputWidget:
    """Create a reactive input field.

    The input is bound to ``value`` when that value is a ``State`` object. If the
    browser sends a change or input event, the state is updated automatically and
    ``on_change`` is called with the new value.

    Args:
        value: Initial value or reactive ``State`` object bound to the field.
        on_change: Optional callback invoked with the new value after editing.
        **kwargs: Additional HTML/input options such as ``type``, ``placeholder``,
            ``readonly``, and ``min``/``max`` for numeric controls.

    Returns:
        An ``InputWidget`` instance.

    Example:
        name = hk.state("World")
        hk.input(name, placeholder="Enter your name...")

        amount = hk.state(10)
        hk.input(amount, type="number", on_change=lambda v: print(v))
    """
    return InputWidget(value, on_change=on_change, **kwargs)

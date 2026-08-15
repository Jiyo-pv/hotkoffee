from typing import Any, Callable, Optional
import html
from hotkoffee.core.component import Component

class ButtonWidget(Component):
    """Component for interactive buttons with WebSocket click dispatching."""

    def __init__(self, value: Any = "Button", on_click: Optional[Callable] = None, **kwargs):
        """Creates a button with an optional server-side click callback."""
        self.on_click = on_click
        super().__init__(value, **kwargs)

    def handle_event(self, event_type: str, data: Any = None) -> None:
        """Runs the click callback for browser click events."""
        if event_type == "click" and self.on_click:
            try:
                self.on_click()
            except Exception as e:
                print(f"[HotKoffee Button Error] Exception in click handler: {e}")

    def render_html(self) -> str:
        """Renders the button as browser HTML."""
        label = html.escape(str(self.get_current_value()))
        return f'<button id="{self.id}" class="hk-widget hk-button">{label}</button>'

def button(value: Any = "Button", on_click: Optional[Callable] = None, **kwargs) -> ButtonWidget:
    """
    Renders an interactive button widget.

    Args:
        value: Button label text, or a reactive hk.state() variable for a dynamic label.
        on_click (Callable, optional): Zero-argument callback executed server-side on click.
        **kwargs: Additional component keyword arguments.

    Returns:
        ButtonWidget: Registered button component instance (auto-added to current layout).

    Example:
        count = hk.state(0)

        def increment():
            count.value += 1

        hk.button("Increment +1", on_click=increment)
        hk.button("Reset", on_click=lambda: setattr(count, 'value', 0))
    """
    return ButtonWidget(value, on_click=on_click, **kwargs)

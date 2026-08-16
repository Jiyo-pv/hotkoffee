from typing import Any, Callable, Optional
import html
from hotkoffee.core.component import Component

class ButtonWidget(Component):
    """Clickable dashboard button widget.

    The button renders as an HTML button and executes an optional callback
    when a browser click event is received.
    """

    def __init__(self, value: Any = "Button", on_click: Optional[Callable] = None, **kwargs):
        """Create a button with an optional callback.

        Args:
            value: Label text or reactive state value shown on the button.
            on_click: Callable invoked when the button is clicked.
            **kwargs: Extra component options passed to the base component.
        """
        self.on_click = on_click
        super().__init__(value, **kwargs)

    def handle_event(self, event_type: str, data: Any = None) -> None:
        """Handle browser dispatch events for the button.

        Args:
            event_type: Event name from the browser, typically "click".
            data: Optional payload sent with the event.
        """
        if event_type == "click" and self.on_click:
            try:
                self.on_click()
            except Exception as e:
                print(f"[HotKoffee Button Error] Exception in click handler: {e}")

    def render_html(self) -> str:
        """Render the button as HTML."""
        label = html.escape(str(self.get_current_value()))
        return f'<button id="{self.id}" class="hk-widget hk-button">{label}</button>'

def button(value: Any = "Button", on_click: Optional[Callable] = None, **kwargs) -> ButtonWidget:
    """Create a button widget.

    Widget:
        ButtonWidget (clickable action button).

    Accepted values:
        value may be plain text or a reactive value.

    Common options:
        on_click: Zero-argument callback fired on click.
        **kwargs: Extra layout/style/component options.

    Returns:
        ButtonWidget: Registered button component.

    Example:
        count = hk.state(0)

        def increment():
            count.value += 1

        hk.button("Increment +1", on_click=increment)
    """
    return ButtonWidget(value, on_click=on_click, **kwargs)

from typing import Any
import html
from hotkoffee.core.component import Component

class PrintButtonWidget(Component):
    """Component for triggering browser page print (window.print())."""

    def render_html(self) -> str:
        """Renders the print button as browser HTML."""
        label = html.escape(str(self.get_current_value() or "🖨️ Print Page"))
        return f'<button id="{self.id}" class="hk-widget hk-button hk-print-btn">{label}</button>'

def print_button(label: Any = "🖨️ Print Page", **kwargs) -> PrintButtonWidget:
    """
    Renders a Print Page button that triggers window.print() in the browser.

    Args:
        label: Button label text (default "🖨️ Print Page").
        **kwargs: Additional component keyword arguments.

    Returns:
        PrintButtonWidget: Registered print button component instance.

    Example:
        hk.print_button("🖨️ Print Dashboard")
    """
    return PrintButtonWidget(label, **kwargs)

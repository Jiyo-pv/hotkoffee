from typing import Any
import html
from hotkoffee.core.component import Component

class PrintButtonWidget(Component):
    """Button that opens the browser's print dialog for the current page."""

    def render_html(self) -> str:
        """Render the print button HTML."""
        label = html.escape(str(self.get_current_value() or "🖨️ Print Page"))
        return f'<button id="{self.id}" class="hk-widget hk-button hk-print-btn">{label}</button>'

def print_button(label: Any = "🖨️ Print Page", **kwargs) -> PrintButtonWidget:
    """Create a button that triggers the browser's print dialog.

    This is helpful for dashboards and reports where users want a quick way to
    print the current page or a report view.

    Args:
        label: Button label text shown to the user.
        **kwargs: Extra component arguments.

    Returns:
        A ``PrintButtonWidget`` instance.

    Example:
        hk.print_button("Print report")
    """
    return PrintButtonWidget(label, **kwargs)

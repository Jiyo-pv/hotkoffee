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
    """Create a print button widget.

    Widget:
        PrintButtonWidget (opens browser print dialog).

    Accepted values:
        label may be plain text or reactive text.

    Common options:
        label: Text shown on the button.

    Returns:
        PrintButtonWidget: Registered print-action component.

    Example:
        hk.print_button("Print report")
    """
    return PrintButtonWidget(label, **kwargs)

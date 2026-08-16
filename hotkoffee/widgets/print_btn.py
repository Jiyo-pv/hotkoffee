from typing import Any
import html
from hotkoffee.core.component import Component

class PrintButtonWidget(Component):
    """Button that triggers the browser print dialog."""

    def render_html(self) -> str:
        """Render the print button HTML."""
        label = html.escape(str(self.get_current_value() or "🖨️ Print Page"))
        return f'<button id="{self.id}" class="hk-widget hk-button hk-print-btn">{label}</button>'

def print_button(label: Any = "🖨️ Print Page", **kwargs) -> PrintButtonWidget:
    """Create a button that triggers browser printing.

    Args:
        label: Button label text.
        **kwargs: Extra component arguments.

    Returns:
        A PrintButtonWidget instance.
    """
    return PrintButtonWidget(label, **kwargs)

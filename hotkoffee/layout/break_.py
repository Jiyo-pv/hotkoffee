from hotkoffee.core.component import Component

class BreakWidget(Component):
    """Horizontal divider line widget."""
    def render_html(self) -> str:
        """Renders the divider as an HTML hr element."""
        return f'<hr id="{self.id}" class="hk-widget hk-divider" />'

def break_(**kwargs) -> BreakWidget:
    """
    Renders a clean horizontal divider line / spacer.

    Example:
        hk.text("Section Header")
        hk.break_()
        hk.text("Section Content")
    """
    return BreakWidget(**kwargs)

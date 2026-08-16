from hotkoffee.core.component import Component

class BreakWidget(Component):
    """Simple divider widget used to separate blocks of content."""

    def render_html(self) -> str:
        """Render the divider as an HTML horizontal rule."""
        return f'<hr id="{self.id}" class="hk-widget hk-divider" />'

def break_(**kwargs) -> BreakWidget:
    """Insert a horizontal divider or visual spacer between sections.

    Use this when a layout needs a clear break between a heading and the next
    set of controls or content blocks.

    Example:
        hk.text("Section Header")
        hk.break_()
        hk.text("Section Content")
    """
    return BreakWidget(**kwargs)

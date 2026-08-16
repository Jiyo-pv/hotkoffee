from typing import Any
import html
from hotkoffee.core.component import Component
from hotkoffee.core.state import State

def _title_value(value: Any) -> str:
    """Resolve a container title from a value, state, or callable."""
    if value is None:
        return ""
    if isinstance(value, State):
        return str(value.value)
    if callable(value):
        return str(value())
    return str(value)

def _container_title_html(title: Any) -> str:
    """Return a safe HTML title block for a container, if present."""
    title_text = _title_value(title)
    if not title_text:
        return ""
    return f'<div class="hk-title">{html.escape(title_text)}</div>'

class ColumnContainer(Component):
    """Vertical layout container for stacking widgets one below another.

    Use this when you want a section to read like a single column: controls,
    text, inputs, and buttons appear in a top-to-bottom sequence.
    """

    def render_html(self) -> str:
        """Render child widgets stacked vertically."""
        title_html = _container_title_html(self.raw_value)
        children_html = "\n".join([child.render_html() for child in self.children])
        return f'<div id="{self.id}" class="hk-widget hk-column">{title_html}{children_html}</div>'

class RowContainer(Component):
    """Horizontal layout container for arranging widgets side by side."""

    def render_html(self) -> str:
        """Render child widgets in a horizontal row."""
        children_html = "\n".join([child.render_html() for child in self.children])
        return f'<div id="{self.id}" class="hk-widget hk-row">{children_html}</div>'

class GridContainer(Component):
    """CSS grid container for dashboard-style layouts.

    Use a grid for multi-panel dashboards where several widgets should align in
    a consistent column layout instead of a single stack.
    """

    def __init__(self, value: Any = None, columns: int = 2, **kwargs):
        """Create a grid container.

        Args:
            value: Optional title shown above the grid.
            columns: Number of grid columns to allocate.
            **kwargs: Extra component arguments.
        """
        self.columns = columns
        super().__init__(value, **kwargs)

    def render_html(self) -> str:
        """Render the grid and its child widgets."""
        title_html = _container_title_html(self.raw_value)
        children_html = "\n".join([child.render_html() for child in self.children])
        return f'<div id="{self.id}" class="hk-widget hk-grid" style="grid-template-columns: repeat({self.columns}, 1fr);">{title_html}{children_html}</div>'

class CardContainer(Component):
    """Card wrapper for grouping related dashboard widgets under one section."""

    def render_html(self) -> str:
        """Render the card and its child widgets."""
        title_html = _container_title_html(self.raw_value)
        children_html = "\n".join([child.render_html() for child in self.children])
        return f'<div id="{self.id}" class="hk-widget hk-card">{title_html}{children_html}</div>'

def column(title: Any = None, **kwargs) -> ColumnContainer:
    """Create a vertical layout container.

    This is commonly used as a context manager to build a section with widgets
    stacked from top to bottom.

    Args:
        title: Optional label shown above the column.
        **kwargs: Extra component arguments.

    Returns:
        A ``ColumnContainer`` instance.

    Example:
        with hk.column("Controls"):
            hk.text("Status")
            hk.button("Run")
    """
    return ColumnContainer(title, **kwargs)

def row(**kwargs) -> RowContainer:
    """Create a horizontal layout container.

    Use this to position widgets side by side, such as labels next to inputs or
    summaries next to charts.

    Returns:
        A ``RowContainer`` instance.

    Example:
        with hk.row():
            hk.text("Name:")
            hk.input(name)
    """
    return RowContainer(**kwargs)

def grid(title: Any = None, columns: int = 2, **kwargs) -> GridContainer:
    """Create a CSS grid layout container.

    Args:
        title: Optional label shown above the grid.
        columns: Number of columns in the grid.
        **kwargs: Extra component arguments.

    Returns:
        A ``GridContainer`` instance.

    Example:
        with hk.grid("Overview", columns=3):
            hk.metric("CPU", cpu_usage)
            hk.metric("Memory", mem_usage)
            hk.metric("Disk", disk_usage)
    """
    return GridContainer(title, columns=columns, **kwargs)

def card(title: Any = None, **kwargs) -> CardContainer:
    """Create a card container for grouping related dashboard widgets.

    Cards provide a clean, bordered section for a block of content such as an
    alert panel, settings panel, or summary area.

    Args:
        title: Optional label shown at the top of the card.
        **kwargs: Extra component arguments.

    Returns:
        A ``CardContainer`` instance.

    Example:
        with hk.card("System"):
            hk.status("Online", system_ok)
            hk.chart(history)
    """
    return CardContainer(title, **kwargs)

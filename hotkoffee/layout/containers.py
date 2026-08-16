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
    """Vertical layout container for stacking widgets in a column."""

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
    """CSS grid container for dashboard-style panel layouts."""

    def __init__(self, value: Any = None, columns: int = 2, **kwargs):
        """Create a grid container.

        Args:
            value: Optional title value shown above the grid.
            columns: Number of columns in the grid.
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
    """Card wrapper for grouping dashboard widgets."""

    def render_html(self) -> str:
        """Render the card and its child widgets."""
        title_html = _container_title_html(self.raw_value)
        children_html = "\n".join([child.render_html() for child in self.children])
        return f'<div id="{self.id}" class="hk-widget hk-card">{title_html}{children_html}</div>'

def column(title: Any = None, **kwargs) -> ColumnContainer:
    """Create a vertical layout container.

    Args:
        title: Optional label shown above the column.
        **kwargs: Extra component arguments.

    Returns:
        A ColumnContainer instance.
    """
    return ColumnContainer(title, **kwargs)

def row(**kwargs) -> RowContainer:
    """Create a horizontal layout container.

    Returns:
        A RowContainer instance.
    """
    return RowContainer(**kwargs)

def grid(title: Any = None, columns: int = 2, **kwargs) -> GridContainer:
    """Create a CSS grid layout container.

    Args:
        title: Optional label shown above the grid.
        columns: Number of columns in the grid.
        **kwargs: Extra component arguments.

    Returns:
        A GridContainer instance.
    """
    return GridContainer(title, columns=columns, **kwargs)

def card(title: Any = None, **kwargs) -> CardContainer:
    """Create a card container for grouping dashboard widgets.

    Args:
        title: Optional label shown at the top of the card.
        **kwargs: Extra component arguments.

    Returns:
        A CardContainer instance.
    """
    return CardContainer(title, **kwargs)

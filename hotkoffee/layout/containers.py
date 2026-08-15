from typing import Any
import html
from hotkoffee.core.component import Component
from hotkoffee.core.state import State

def _title_value(value: Any) -> str:
    """Resolves a container title from raw, State, callable, or None values."""
    if value is None:
        return ""
    if isinstance(value, State):
        return str(value.value)
    if callable(value):
        return str(value())
    return str(value)

def _container_title_html(title: Any) -> str:
    """Renders optional container title HTML."""
    title_text = _title_value(title)
    if not title_text:
        return ""
    return f'<div class="hk-title">{html.escape(title_text)}</div>'

class ColumnContainer(Component):
    """Vertical flexbox layout container."""
    def render_html(self) -> str:
        """Renders child widgets stacked vertically."""
        title_html = _container_title_html(self.raw_value)
        children_html = "\n".join([child.render_html() for child in self.children])
        return f'<div id="{self.id}" class="hk-widget hk-column">{title_html}{children_html}</div>'

class RowContainer(Component):
    """Horizontal flexbox layout container."""
    def render_html(self) -> str:
        """Renders child widgets in a horizontal row."""
        children_html = "\n".join([child.render_html() for child in self.children])
        return f'<div id="{self.id}" class="hk-widget hk-row">{children_html}</div>'

class GridContainer(Component):
    """CSS Grid layout container."""
    def __init__(self, value: Any = None, columns: int = 2, **kwargs):
        """Creates a grid container with the requested number of columns."""
        self.columns = columns
        super().__init__(value, **kwargs)

    def render_html(self) -> str:
        """Renders child widgets in a CSS grid."""
        title_html = _container_title_html(self.raw_value)
        children_html = "\n".join([child.render_html() for child in self.children])
        return f'<div id="{self.id}" class="hk-widget hk-grid" style="grid-template-columns: repeat({self.columns}, 1fr);">{title_html}{children_html}</div>'

class CardContainer(Component):
    """Styled dark-surface card container."""
    def render_html(self) -> str:
        """Renders child widgets inside a card surface."""
        title_html = _container_title_html(self.raw_value)
        children_html = "\n".join([child.render_html() for child in self.children])
        return f'<div id="{self.id}" class="hk-widget hk-card">{title_html}{children_html}</div>'

def column(title: Any = None, **kwargs) -> ColumnContainer:
    """
    Context manager for stacking widgets vertically.

    Example:
        with hk.column("Controls"):
            hk.text("First item")
            hk.text("Second item")
    """
    return ColumnContainer(title, **kwargs)

def row(**kwargs) -> RowContainer:
    """
    Context manager for arranging widgets horizontally in a flex row.

    Example:
        with hk.row():
            hk.text("Label:")
            hk.button("Click", on_click=fn)
    """
    return RowContainer(**kwargs)

def grid(title: Any = None, columns: int = 2, **kwargs) -> GridContainer:
    """
    Context manager for arranging widgets in an n-column CSS grid.

    Args:
        columns (int): Number of grid columns (default 2).

    Example:
        with hk.grid("Metrics", columns=3):
            hk.card()
            hk.card()
            hk.card()
    """
    return GridContainer(title, columns=columns, **kwargs)

def card(title: Any = None, **kwargs) -> CardContainer:
    """
    Context manager for wrapping widgets in a dark-surface card container.

    Example:
        with hk.card("Card Title"):
            hk.button("Action")
    """
    return CardContainer(title, **kwargs)

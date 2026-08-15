from typing import Any
import html
from hotkoffee.core.component import Component

class ImageWidget(Component):
    """Component for displaying images from URLs, local paths, or base64 streams."""

    def render_html(self) -> str:
        """Renders the image as an HTML img element."""
        src = html.escape(str(self.get_current_value() or ""))
        alt = html.escape(self.kwargs.get("alt", "Image"))
        return f'<img id="{self.id}" class="hk-widget hk-image" src="{src}" alt="{alt}" />'

def image(value: Any = "", **kwargs) -> ImageWidget:
    """
    Renders an image from a URL, local path, or base64 data URI.

    Args:
        value: Image source URL, file path, or reactive state variable.
        alt (str, optional): Alt text description for accessibility.
        **kwargs: Additional component keyword arguments.

    Returns:
        ImageWidget: Registered image component instance.

    Example:
        hk.image("https://example.com/logo.png", alt="Logo")
    """
    return ImageWidget(value, **kwargs)

from typing import Any
import base64
import html
import mimetypes
import os
from hotkoffee.core.component import Component

class ImageWidget(Component):
    """Image widget for URLs, local files, and base64 data sources.

    Use this for logos, product images, screenshots, and other visual content in
    the dashboard. Local file paths are converted to inlined base64 data URIs so
    they display correctly without requiring a separate static asset server.
    """

    def _resolve_src(self, value: str) -> str:
        """Resolve a value into a browser-safe image source string.

        URLs and data URIs pass through unchanged. Local filesystem paths are
        converted to base64 data URIs so they can be displayed directly.
        """
        if not value:
            return ""
        if value.startswith(("http://", "https://", "data:")):
            return value
        if os.path.isfile(value):
            mime, _ = mimetypes.guess_type(value)
            mime = mime or "application/octet-stream"
            with open(value, "rb") as f:
                encoded = base64.b64encode(f.read()).decode("ascii")
            return f"data:{mime};base64,{encoded}"
        return value

    def render_html(self) -> str:
        """Render the image element as HTML."""
        raw_value = str(self.get_current_value() or "")
        src = html.escape(self._resolve_src(raw_value))
        alt = html.escape(self.kwargs.get("alt", "Image"))
        return f'<img id="{self.id}" class="hk-widget hk-image" src="{src}" alt="{alt}" />'

def image(value: Any = "", **kwargs) -> ImageWidget:
    """Create an image widget.

    Widget:
        ImageWidget (renders an ``<img>`` element).

    Accepted values:
        value may be an HTTP/HTTPS URL, local file path, data URI, or ``State``.
        Local files are converted to base64 data URIs automatically.

    Common options:
        alt: Alternate text for accessibility.

    Returns:
        ImageWidget: Registered image component.

    Example:
        hk.image("https://example.com/logo.png", alt="Brand logo")
        hk.image("./images/device.png")
    """
    return ImageWidget(value, **kwargs)
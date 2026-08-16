from typing import Any
import base64
import html
import mimetypes
import os
from hotkoffee.core.component import Component

class ImageWidget(Component):
    """Image widget for URLs, local files, and base64 data sources."""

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
    """Create an image widget from a URL, file path, or data URI.

    Args:
        value: Image source or reactive state containing the source.
        **kwargs: Additional component arguments such as alt text.

    Returns:
        An ImageWidget instance.
    """
    return ImageWidget(value, **kwargs)
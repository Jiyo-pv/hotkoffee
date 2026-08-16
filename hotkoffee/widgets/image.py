from typing import Any
import base64
import html
import mimetypes
import os
from hotkoffee.core.component import Component

class ImageWidget(Component):
    """Component for displaying images from URLs, local paths, or base64 streams."""

    def _resolve_src(self, value: str) -> str:
        """Resolves a raw image value into a browser-usable src attribute.

        URLs and data URIs pass through unchanged. Local file paths that
        exist on disk are read and inlined as base64 data URIs, since the
        server has no route that can serve arbitrary local files directly.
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
        """Renders the image as an HTML img element."""
        raw_value = str(self.get_current_value() or "")
        src = html.escape(self._resolve_src(raw_value))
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
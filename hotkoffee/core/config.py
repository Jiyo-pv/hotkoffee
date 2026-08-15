import re
from typing import Dict

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

DEFAULT_THEME = {
    "table": "#141417",
    "text": "#f4f4f5",
    "chart": "#3b82f6",
    "button": "#3b82f6",
    "input": "#3b82f6",
    "body": "#09090b",
}

COLOR_KEYS = set(DEFAULT_THEME)

CSS_VAR_MAP = {
    "table": "--hk-table-color",
    "text": "--hk-text-color",
    "chart": "--hk-chart-color",
    "button": "--hk-button-color",
    "button_hover": "--hk-button-hover-color",
    "input": "--hk-input-color",
    "body": "--hk-body-color",
}

def darken_hex(color: str, amount: float = 0.12) -> str:
    """Returns a darker #rrggbb color by the requested amount."""
    if not HEX_RE.match(color or ""):
        return color
    factor = 1 - amount
    r = max(0, min(255, int(int(color[1:3], 16) * factor)))
    g = max(0, min(255, int(int(color[3:5], 16) * factor)))
    b = max(0, min(255, int(int(color[5:7], 16) * factor)))
    return f"#{r:02x}{g:02x}{b:02x}"

def parse_config(config_string: str) -> Dict[str, str]:
    """Parses a user theme config string into validated key/value pairs."""
    parsed: Dict[str, str] = {}
    for raw_entry in (config_string or "").split(","):
        entry = raw_entry.strip()
        if not entry:
            continue
        if ":" not in entry:
            print(f"[HotKoffee Config] Ignored malformed entry: {entry}")
            continue
        key, value = [part.strip() for part in entry.split(":", 1)]
        if key in COLOR_KEYS or key == "button_hover":
            if HEX_RE.match(value):
                parsed[key] = value.lower()
            else:
                print(f"[HotKoffee Config] Ignored invalid color for {key}: {value}")
        elif key == "radius":
            if value in ("rounded", "sharp"):
                parsed[key] = value
            else:
                print(f"[HotKoffee Config] Ignored invalid radius: {value}")
        else:
            print(f"[HotKoffee Config] Ignored unknown key: {key}")
    return parsed

def normalize_config(parsed: Dict[str, str]) -> Dict[str, str]:
    """Merges parsed theme values with defaults and derived values."""
    normalized = dict(DEFAULT_THEME)
    normalized.update({key: value for key, value in parsed.items() if key in COLOR_KEYS})
    normalized["button_hover"] = parsed.get("button_hover") or darken_hex(normalized["button"])
    normalized["radius"] = parsed.get("radius", "rounded")
    return normalized

def config_to_css_vars(config: Dict[str, str]) -> Dict[str, str]:
    """Converts a theme config dict into CSS custom property values."""
    normalized = normalize_config(config)
    css_vars = {
        CSS_VAR_MAP[key]: normalized[key]
        for key in ("table", "text", "chart", "button", "button_hover", "input", "body")
    }
    css_vars["--hk-radius"] = "10px" if normalized["radius"] == "rounded" else "0px"
    return css_vars

def config_to_style(config: Dict[str, str]) -> str:
    """Renders theme config as an inline style tag."""
    css_vars = config_to_css_vars(config)
    declarations = ";".join(f"{name}:{value}" for name, value in css_vars.items())
    return f"<style>:root{{{declarations};}}</style>"

def set_config(config_string: str) -> Dict[str, str]:
    """Applies a theme config string to the current app and returns CSS vars."""
    from hotkoffee.core.app import get_app
    parsed = parse_config(config_string)
    get_app().theme_config = parsed
    return config_to_css_vars(parsed)

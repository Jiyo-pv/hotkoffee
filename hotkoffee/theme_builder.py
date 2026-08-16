import pandas as pd
import hotkoffee as hk
from hotkoffee.core.config import DEFAULT_THEME, darken_hex

def build_theme_builder() -> None:
    """Builds the built-in interactive theme configuration app."""
    hk.get_app().reset()
    hk.title("Theme Builder")

    text_color = hk.state(DEFAULT_THEME["text"])
    chart_color = hk.state(DEFAULT_THEME["chart"])
    table_color = hk.state(DEFAULT_THEME["table"])
    button_color = hk.state(DEFAULT_THEME["button"])
    button_hover = hk.state(darken_hex(DEFAULT_THEME["button"]))
    button_hover_manual = hk.state(False)
    input_color = hk.state(DEFAULT_THEME["input"])
    body_color = hk.state(DEFAULT_THEME["body"])
    rounded = hk.state(True)
    config_string = hk.state("")
    style_tag = hk.state("")

    def update_generated_config() -> None:
        """Refreshes generated config text and live style preview."""
        parts = [
            f"table:{table_color.value}",
            f"text:{text_color.value}",
            f"chart:{chart_color.value}",
            f"button:{button_color.value}",
        ]
        if button_hover_manual.value:
            parts.append(f"button_hover:{button_hover.value}")
        parts.extend([
            f"input:{input_color.value}",
            f"body:{body_color.value}",
            f"radius:{'rounded' if rounded.value else 'sharp'}",
        ])
        config_string.value = ",".join(parts)
        radius = "10px" if rounded.value else "0px"
        style_tag.value = (
            "<style>"
            f":root{{--hk-body-color:{body_color.value};--hk-text-color:{text_color.value};"
            f"--hk-chart-color:{chart_color.value};--hk-table-color:{table_color.value};"
            f"--hk-button-color:{button_color.value};--hk-button-hover-color:{button_hover.value};"
            f"--hk-input-color:{input_color.value};--hk-radius:{radius};}}"
            "</style>"
        )

    def update_button(value):
        """Updates the button color and derived hover color if needed."""
        button_color.value = value
        if not button_hover_manual.value:
            button_hover.value = darken_hex(value)
        update_generated_config()

    def update_button_hover(value):
        """Updates the manually selected button hover color."""
        button_hover_manual.value = True
        button_hover.value = value
        update_generated_config()

    def update_state(state_obj):
        """Builds an on_change callback for a color state."""
        def _update(value):
            """Stores the input value and refreshes generated config."""
            state_obj.value = value
            update_generated_config()
        return _update

    def update_rounded(value):
        """Updates the rounded-corners option from a checkbox value."""
        rounded.value = bool(value)
        update_generated_config()

    update_generated_config()

    hk.text(style_tag, raw=True)

    with hk.row():
        with hk.column("Widget Colors"):
            hk.text("Text")
            hk.input(text_color, type="color", on_change=update_state(text_color))
            hk.text("Chart")
            hk.input(chart_color, type="color", on_change=update_state(chart_color))
            hk.text("Table")
            hk.input(table_color, type="color", on_change=update_state(table_color))
            hk.text("Button")
            hk.input(button_color, type="color", on_change=update_button)
            hk.text("Button hover")
            hk.input(button_hover, type="color", on_change=update_button_hover)
            hk.text("Input")
            hk.input(input_color, type="color", on_change=update_state(input_color))
            hk.text("Body")
            hk.input(body_color, type="color", on_change=update_state(body_color))
            with hk.row():
                hk.input(rounded, type="checkbox", on_change=update_rounded)
                hk.text("Rounded corners")
        with hk.column("Preview"):
            hk.text("Sample text")
            hk.chart(
                [12, 19, 15, 23, 18],
                type="line",
                title="Sample Chart",
                color=chart_color,
            )
            hk.table(
                pd.DataFrame([
                    {"Product": "Espresso", "Orders": 42},
                    {"Product": "Latte", "Orders": 58},
                ]),
                editable=False,
            )
            hk.button("Sample Button")
            hk.input(hk.state("Sample input"))

    with hk.card("Generated Config"):
        config_input = hk.input(config_string, readonly=True)
        hk.text(
            f'<button class="hk-widget hk-button hk-copy-config" data-copy-target="{config_input.id}">Copy</button>',
            raw=True,
        )

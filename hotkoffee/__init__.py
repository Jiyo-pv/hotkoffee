"""HotKoffee public API.

HotKoffee is a lightweight reactive UI framework for building interactive
Python dashboards and web apps with a simple top-level API.

Typical usage pattern:
    import hotkoffee as hk

    count = hk.state(0)

    def increment():
        count.value += 1

    hk.text("Count:", count)
    hk.button("Increment +1", on_click=increment)
    hk.run()

Public API overview:
    hk.state(initial_value) -> reactive State container
    hk.text(*args, **kwargs) -> text or HTML-like label widget
    hk.title(value, **kwargs) -> page title
    hk.button(value="Button", on_click=None, **kwargs) -> clickable button
    hk.input(value=None, on_change=None, **kwargs) -> field; common types include
        "text", "number", "checkbox", "color", and "colour"
    hk.image(value="", **kwargs) -> image from URL, file path, or data URI
    hk.chart(value=None, type="line", **kwargs) -> chart widget
    hk.metric(title="Metric", value=0, **kwargs) -> KPI card
    hk.status(title="Status", value=True, **kwargs) -> status indicator
    hk.table(..., editable=True, max_rows=None, exportable=False, **kwargs)
        -> live table widget
    hk.print_button(label="🖨️ Print Page", **kwargs) -> browser print button
    hk.toast(message, type="info", duration=4000) -> transient alert
    hk.notifications(**kwargs) -> bell-style notification panel
    hk.column(title=None, **kwargs), hk.row(**kwargs), hk.grid(title=None, columns=2, **kwargs), hk.card(title=None, **kwargs)
        -> layout containers
    hk.break_(**kwargs) -> divider/spacer
    hk.read_csv(path, as_state=True), hk.save_csv(data_source, path)
    hk.run_background(fn, *args, **kwargs) -> daemon worker thread
    hk.set_config(config_string) -> apply theme values
    hk.run(host="127.0.0.1", port=None, desktop=False, reload=False, open_browser=True, config=False)
        -> launch the app

Most widgets accept extra keyword options such as layout metadata, styling,
placeholder text, and type-specific controls. If you want the details for a
specific helper, use help(hk.metric), help(hk.input), help(hk.table), etc.
"""

from hotkoffee.core.state import state, State
from hotkoffee.core.config import set_config
from hotkoffee.core.background import run_background
from hotkoffee.core.component import Component
from hotkoffee.core.app import get_app, Application
from hotkoffee.core.rolling import push, RollingState

from hotkoffee.widgets.text import text, TextWidget
from hotkoffee.widgets.title import title, TitleWidget
from hotkoffee.widgets.chart import chart, ChartWidget
from hotkoffee.widgets.table import table, TableWidget
from hotkoffee.widgets.button import button, ButtonWidget
from hotkoffee.widgets.input import input, InputWidget
from hotkoffee.widgets.image import image, ImageWidget
from hotkoffee.widgets.metric import metric, MetricCardWidget
from hotkoffee.widgets.status import status, StatusCardWidget
from hotkoffee.widgets.print_btn import print_button, PrintButtonWidget
from hotkoffee.widgets.notifications import notifications, NotificationsWidget

from hotkoffee.layout.containers import column, row, grid, card
from hotkoffee.layout.break_ import break_

from hotkoffee.data.csv import read_csv, save_csv
from hotkoffee.widgets.toast import toast
from hotkoffee.renderers.web.server import run

__all__ = [
    "state",
    "State",
    "push",
    "RollingState",
    "set_config",
    "run_background",
    "Component",
    "Application",
    "get_app",
    "text",
    "TextWidget",
    "title",
    "TitleWidget",
    "chart",
    "ChartWidget",
    "table",
    "TableWidget",
    "button",
    "ButtonWidget",
    "input",
    "InputWidget",
    "image",
    "ImageWidget",
    "metric",
    "MetricCardWidget",
    "status",
    "StatusCardWidget",
    "print_button",
    "PrintButtonWidget",
    "column",
    "row",
    "grid",
    "card",
    "toast",
    "notifications",
    "NotificationsWidget",
    "break_",
    "read_csv",
    "save_csv",
    "run"
]


def __dir__():
    """Expose the public API names for discoverability in REPL and help tools."""
    return sorted(__all__)

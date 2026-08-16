"""HotKoffee public API.

HotKoffee is a lightweight reactive UI framework for building interactive
Python dashboards and web apps with a single, simple API.

Typical usage pattern:
    import hotkoffee as hk

    count = hk.state(0)

    def increment():
        count.value += 1

    hk.text("Count:", count)
    hk.button("Increment +1", on_click=increment)
    hk.run()

The package exposes widgets, layout containers, state helpers, CSV utilities,
and the app runner from the top-level ``hk`` namespace. Most components can be
bound to a reactive ``State`` object so that updating ``.value`` refreshes the
browser automatically.
"""

from hotkoffee.core.state import state, State
from hotkoffee.core.config import set_config
from hotkoffee.core.background import run_background
from hotkoffee.core.component import Component
from hotkoffee.core.app import get_app
from hotkoffee.core.rolling import push, RollingState

from hotkoffee.widgets.text import text
from hotkoffee.widgets.title import title
from hotkoffee.widgets.chart import chart
from hotkoffee.widgets.table import table
from hotkoffee.widgets.button import button
from hotkoffee.widgets.input import input
from hotkoffee.widgets.image import image
from hotkoffee.widgets.metric import metric
from hotkoffee.widgets.status import status
from hotkoffee.widgets.print_btn import print_button

from hotkoffee.layout.containers import column, row, grid, card
from hotkoffee.layout.break_ import break_

from hotkoffee.data.csv import read_csv, save_csv
from hotkoffee.widgets.toast import toast
from hotkoffee.widgets.notifications import notifications
from hotkoffee.renderers.web.server import run

__all__ = [
    "state",
    "State",
    "push",
    "RollingState",
    "set_config",
    "run_background",
    "Component",
    "get_app",
    "text",
    "title",
    "chart",
    "table",
    "button",
    "input",
    "image",
    "metric",
    "status",
    "print_button",
    "column",
    "row",
    "grid",
    "card",
    "toast",
    "notifications",
    "break_",
    "read_csv",
    "save_csv",
    "run"
]

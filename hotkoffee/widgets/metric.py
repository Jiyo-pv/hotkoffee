from typing import Any

from hotkoffee.core.component import Component
from hotkoffee.core.state import State


class MetricCardWidget(Component):
    """Summary card for a key value or KPI.

    This widget is useful for dashboards where you want a bold headline value
    paired with a short label, such as temperature, revenue, user counts, or
    uptime. Both the title and value can be reactive.
    """

    def __init__(self, title: Any = "Metric", value: Any = 0, **kwargs):
        """Create a metric card.

        Args:
            title: Label shown above the value.
            value: Current metric value, which may be a reactive State.
            **kwargs: Extra component options.
        """
        self.title = title
        super().__init__(value, **kwargs)

    def _resolve_title(self) -> str:
        val = self.title
        if isinstance(val, State):
            return str(val.value)
        if callable(val):
            return str(val())
        return str(val or "")

    def get_current_value(self) -> Any:
        """Return the current value from the backing state or raw value."""
        val = super().get_current_value()
        return val

    def render_html(self) -> str:
        """Render the metric as a dashboard card."""
        title = self._resolve_title()
        value = self.get_current_value()
        return (
            f'<div id="{self.id}" class="hk-widget hk-metric-card">'
            f'<div class="hk-metric-title">{title}</div>'
            f'<div class="hk-metric-value">{value}</div>'
            f'</div>'
        )


def metric(title: Any = "Metric", value: Any = 0, **kwargs) -> MetricCardWidget:
    """Create a metric widget.

    Widget:
        MetricCardWidget (KPI/summary card).

    Accepted values:
        title and value may be raw values, ``State`` values, or callables.

    Common options:
        title: Label shown above the metric value.
        value: Main value shown in large text.

    Returns:
        MetricCardWidget: Registered metric card component.

    Example:
        temp = hk.state(68)
        hk.metric("Temperature", temp)
    """
    return MetricCardWidget(title, value, **kwargs)

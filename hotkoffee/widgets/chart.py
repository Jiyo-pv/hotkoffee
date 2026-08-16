import json
from typing import Any, Dict, List
from hotkoffee.core.component import Component
from hotkoffee.core.state import State

def _value(val: Any) -> Any:
    """Resolve a state, callable, or raw value for chart options."""
    if isinstance(val, State):
        return val.value
    if callable(val):
        return val()
    return val

class ChartWidget(Component):
    """Chart.js-backed widget for live dashboard visualizations."""

    def __init__(self, value: Any = None, type: str = "line", **kwargs):
        """Create a chart widget.

        Args:
            value: Chart data source such as a list, dict, DataFrame, or State.
            type: Chart type, such as "line", "bar", "doughnut", or "pie".
            **kwargs: Extra component and chart options such as title or color.
        """
        self.chart_type = type
        super().__init__(value, **kwargs)

    def _format_chart_data(self) -> Dict[str, Any]:
        """Convert the current data source into Chart.js-ready payload data."""
        val = self.get_current_value()
        title = self.kwargs.get("title", "Telemetry")
        color = _value(self.kwargs.get("color", "#3b82f6"))
        labels: List[Any] = []
        data: List[Any] = []

        if isinstance(val, dict):
            labels = val.get("labels", [])
            data = val.get("data", [])
            if "datasets" in val:
                return val
        elif isinstance(val, (list, tuple)):
            data = list(val)
            labels = [f"#{i+1:02d}" for i in range(len(data))]
        elif hasattr(val, "columns"):
            try:
                df = val
                labels = list(df.index.astype(str))
                data = list(df.iloc[:, 0]) if len(df.columns) > 0 else []
            except Exception:
                labels, data = [], []

        return {
            "title": title,
            "labels": labels,
            "datasets": [{
                "label": title,
                "data": data,
                "borderColor": color,
                "backgroundColor": color,
                "tension": 0.2,
                "fill": True,
                "pointRadius": 3
            }]
        }

    def render_html(self) -> str:
        """Render the chart canvas and dataset into HTML."""
        chart_data = self._format_chart_data()
        data_json = json.dumps(chart_data).replace("'", "&apos;").replace('"', "&quot;")
        return (
            f'<div class="hk-chart-container">'
            f'<canvas id="{self.id}" class="hk-widget hk-chart-canvas" '
            f'data-chart-type="{self.chart_type}" data-chart-data="{data_json}"></canvas>'
            f'</div>'
        )

    def get_update_payload(self) -> Dict[str, Any]:
        """Return the chart update payload used for browser patching."""
        formatted = self._format_chart_data()
        return {
            "type": "chart_update",
            "payload": {
                "id": self.id,
                "labels": formatted.get("labels", []),
                "datasets": formatted.get("datasets", [])
            }
        }

    def _on_state_changed(self, new_value: Any) -> None:
        """Broadcast a chart update when bound state changes."""
        from hotkoffee.core.app import get_app
        get_app().broadcast_update(self.get_update_payload())

def chart(value: Any = None, type: str = "line", **kwargs) -> ChartWidget:
    """Create a chart widget backed by the browser's Chart.js rendering.

    Charts are useful for telemetry, summaries, and any dashboard metric that
    changes over time. The data can come from a list, dict, pandas DataFrame, or
    a reactive ``State`` holding one of those values.

    Args:
        value: Data source for the chart. Accepts a list, dict, DataFrame, or a
            reactive ``State`` containing one of those values.
        type: Chart type, such as ``"line"``, ``"bar"``, ``"doughnut"``, or
            ``"pie"``.
        **kwargs: Additional options such as ``title``, ``color``, or other
            component metadata.

    Returns:
        A ``ChartWidget`` instance.

    Example:
        sales = hk.state([10, 25, 30, 45])
        hk.chart(sales, type="bar", title="Monthly Sales")
    """
    return ChartWidget(value, type=type, **kwargs)

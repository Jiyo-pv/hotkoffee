import json
from typing import Any, Dict, List
from hotkoffee.core.component import Component
from hotkoffee.core.state import State

def _value(val: Any) -> Any:
    """Resolves raw, State, or callable values for chart options."""
    if isinstance(val, State):
        return val.value
    if callable(val):
        return val()
    return val

class ChartWidget(Component):
    """Component for rendering live-updating Chart.js charts."""

    def __init__(self, value: Any = None, type: str = "line", **kwargs):
        """Creates a chart widget of the requested Chart.js type."""
        self.chart_type = type
        super().__init__(value, **kwargs)

    def _format_chart_data(self) -> Dict[str, Any]:
        """Normalizes supported chart inputs into Chart.js data."""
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
        elif hasattr(val, "columns"): # pandas DataFrame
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
        """Renders the chart canvas and serialized dataset."""
        chart_data = self._format_chart_data()
        data_json = json.dumps(chart_data).replace("'", "&apos;").replace('"', "&quot;")
        return (
            f'<div class="hk-chart-container">'
            f'<canvas id="{self.id}" class="hk-widget hk-chart-canvas" '
            f'data-chart-type="{self.chart_type}" data-chart-data="{data_json}"></canvas>'
            f'</div>'
        )

    def get_update_payload(self) -> Dict[str, Any]:
        """Returns the lightweight chart update payload for the browser."""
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
        """Broadcasts a chart-specific update when bound state changes."""
        from hotkoffee.core.app import get_app
        get_app().broadcast_update(self.get_update_payload())

def chart(value: Any = None, type: str = "line", **kwargs) -> ChartWidget:
    """
    Renders a live-updating Chart.js chart bound to a reactive state variable.

    Args:
        value: One of:
            - list of numbers     → auto-labels as #01, #02, ...
            - dict with 'labels' and 'data' keys  → custom axis labels
            - pd.DataFrame        → uses index as X-axis, first numeric column as Y
            - hk.state()          → chart updates automatically whenever state changes
        type (str): Chart type. One of: 'line', 'bar', 'doughnut', 'pie'. Defaults to 'line'.
        title (str, optional): Chart title shown in the legend.

    Returns:
        ChartWidget: Registered chart component instance (auto-added to current layout).

    Note:
        When bound to an hk.state(), chart updates are sent as lightweight WebSocket
        'chart_update' messages that patch Chart.js datasets in-place without
        destroying or rebuilding the canvas (no flicker, no animation reset).

    Example:
        # Static chart
        hk.chart([10, 25, 30, 45], type="bar", title="Monthly Sales")

        # Live streaming chart
        history = hk.state([20.0, 21.5, 22.3])

        def sensor_loop():
            while True:
                time.sleep(1)
                history.value = history.value[-19:] + [read_sensor()]

        hk.chart(history, type="line", title="Live Temperature (°C)")
        hk.run_background(sensor_loop)
    """
    return ChartWidget(value, type=type, **kwargs)

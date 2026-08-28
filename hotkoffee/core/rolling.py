from typing import Any, List
from hotkoffee.core.state import State
from datetime import datetime

def push(state_obj: State, new_value: Any, max_points: int = 60) -> None:
    if not isinstance(state_obj, State):
        raise TypeError("push() expects a hotkoffee State instance")

    # Get current list from the State
    values = list(state_obj.value or [])

    values.append({
        "time": datetime.now().strftime("%H:%M:%S"),
        "value": new_value
    })

    if len(values) > max_points:
        values = values[-max_points:]

    state_obj.value = values


class RollingState(State):
    """A State wrapper that keeps a rolling history list with push().

    Example:
        temps = RollingState([20, 21, 22], max_points=30)
        temps.push(23.5)
    """

    def __init__(self, initial_value: List[Any] | None = None, max_points: int = 60):
        if initial_value is None:
            initial_value = []
        super().__init__(list(initial_value))
        self.max_points = max_points

    def push(self, new_value: Any) -> None:
        """Append a new value to the rolling list and keep it capped."""
        push(self, new_value, max_points=self.max_points)

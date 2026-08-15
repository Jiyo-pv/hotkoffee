import uuid
from typing import TypeVar, Generic, Callable, List, Any

T = TypeVar("T")

class State(Generic[T]):
    """
    Reactive state variable wrapper for HotKoffee.
    Reading .value returns the current value.
    Setting .value updates the value and notifies all subscribed widgets/components.
    """
    def __init__(self, initial_value: T):
        """Creates state with an initial value and no listeners."""
        self._value = initial_value
        self._listeners: List[Callable[[T], None]] = []
        self._id = f"state_{uuid.uuid4().hex[:8]}"

    @property
    def value(self) -> T:
        """Returns the current state value."""
        return self._value

    @value.setter
    def value(self, new_value: T) -> None:
        """Sets the current value and notifies listeners when it changes."""
        # Mutable containers (list, dict, set, DataFrame) always notify as in-place mutations or shape mismatches bypass simple != equality.
        should_notify = False
        try:
            if hasattr(new_value, "equals") and hasattr(self._value, "equals"):
                should_notify = not self._value.equals(new_value)
            elif isinstance(new_value, (list, dict, set)):
                should_notify = True
            else:
                should_notify = (self._value != new_value)
        except Exception:
            should_notify = True

        if should_notify:
            self._value = new_value
            self.notify()

    def subscribe(self, callback: Callable[[T], None]) -> None:
        """Register a listener that is called whenever this state changes."""
        if callback not in self._listeners:
            self._listeners.append(callback)

    def unsubscribe(self, callback: Callable[[T], None]) -> None:
        """Remove a previously registered listener."""
        if callback in self._listeners:
            self._listeners.remove(callback)

    def notify(self) -> None:
        """Manually fire all listeners. Useful if you mutate a mutable object in-place."""
        for callback in list(self._listeners):
            try:
                callback(self._value)
            except Exception as e:
                print(f"[HotKoffee State Error] Exception in state listener: {e}")

    # Convenient operator overloads
    def __str__(self) -> str:
        """Returns the wrapped value as a string."""
        return str(self._value)

    def __repr__(self) -> str:
        """Returns a developer-friendly representation of the state."""
        return f"hk.state({self._value!r})"

    def __int__(self) -> int:
        """Returns the wrapped value as an integer."""
        return int(self._value)

    def __float__(self) -> float:
        """Returns the wrapped value as a float."""
        return float(self._value)

    def __add__(self, other: Any) -> Any:
        """Adds the wrapped value to another raw value or State."""
        return self._value + (other.value if isinstance(other, State) else other)

    def __radd__(self, other: Any) -> Any:
        """Adds another raw value or State to the wrapped value."""
        return (other.value if isinstance(other, State) else other) + self._value

    def __sub__(self, other: Any) -> Any:
        """Subtracts another raw value or State from the wrapped value."""
        return self._value - (other.value if isinstance(other, State) else other)

    def __rsub__(self, other: Any) -> Any:
        """Subtracts the wrapped value from another raw value or State."""
        return (other.value if isinstance(other, State) else other) - self._value


def state(initial_value: Any) -> State:
    """
    Creates a new reactive state variable.

    Args:
        initial_value: Starting value — any Python type (int, float, str, list, dict, pd.DataFrame).

    Returns:
        State: A reactive wrapper. Assign to .value to trigger live UI updates.

    Example:
        count = hk.state(0)
        count.value += 1          # all widgets bound to count re-render instantly

        history = hk.state([])    # list — reassign the whole list to trigger update
        history.value = history.value + [new_val]

        df_state = hk.state(pd.DataFrame())   # DataFrame reactive state
    """
    return State(initial_value)

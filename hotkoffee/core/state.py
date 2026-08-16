import uuid
from typing import TypeVar, Generic, Callable, List, Any

T = TypeVar("T")

class State(Generic[T]):
    """Reactive value container for HotKoffee components.

    A ``State`` object wraps any Python value and notifies all subscribed
    listeners whenever ``.value`` is reassigned. Widgets that read a state
    automatically re-render when the value changes, making it the core primitive
    for building live dashboards.

    Example:
        count = hk.state(0)
        count.value += 1
        hk.text("Count:", count)
    """

    def __init__(self, initial_value: T):
        """Create a state container with an initial value.

        Args:
            initial_value: The starting value to store, such as a number, string,
                list, dict, or DataFrame.
        """
        self._value = initial_value
        self._listeners: List[Callable[[T], None]] = []
        self._id = f"state_{uuid.uuid4().hex[:8]}"

    @property
    def value(self) -> T:
        """Return the current wrapped value.

        Assigning a new value triggers subscriptions and any widgets bound to this
        state refresh automatically.
        """
        return self._value

    @value.setter
    def value(self, new_value: T) -> None:
        """Set the state and notify listeners when the value changes.

        Args:
            new_value: Replacement value to assign.
        """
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
        """Register a callback triggered on every state update.

        Args:
            callback: Function called with the new value.
        """
        if callback not in self._listeners:
            self._listeners.append(callback)

    def unsubscribe(self, callback: Callable[[T], None]) -> None:
        """Remove a previously subscribed callback.

        Args:
            callback: Callback to unregister.
        """
        if callback in self._listeners:
            self._listeners.remove(callback)

    def notify(self) -> None:
        """Notify all subscribers of the latest state value.

        This is useful when mutable objects are updated in place and need to
        trigger UI refreshes explicitly.
        """
        for callback in list(self._listeners):
            try:
                callback(self._value)
            except Exception as e:
                print(f"[HotKoffee State Error] Exception in state listener: {e}")

    def __str__(self) -> str:
        """Return the wrapped value as a string."""
        return str(self._value)

    def __repr__(self) -> str:
        """Return a developer-friendly description of the state."""
        return f"hk.state({self._value!r})"

    def __int__(self) -> int:
        """Cast the wrapped value to int."""
        return int(self._value)

    def __float__(self) -> float:
        """Cast the wrapped value to float."""
        return float(self._value)

    def __add__(self, other: Any) -> Any:
        """Add the wrapped value to another value or state."""
        return self._value + (other.value if isinstance(other, State) else other)

    def __radd__(self, other: Any) -> Any:
        """Add another value or state to the wrapped value."""
        return (other.value if isinstance(other, State) else other) + self._value

    def __sub__(self, other: Any) -> Any:
        """Subtract another value or state from the wrapped value."""
        return self._value - (other.value if isinstance(other, State) else other)

    def __rsub__(self, other: Any) -> Any:
        """Subtract the wrapped value from another value or state."""
        return (other.value if isinstance(other, State) else other) - self._value


def state(initial_value: Any) -> State:
    """Create a new reactive state object.

    This is the main way to build live UI values in HotKoffee. Pass the initial
    value, then bind it into widgets and update ``state.value`` in response to
    user actions, timers, sensors, or network events.

    Args:
        initial_value: Starting value for the state, such as a number, string,
            list, dict, DataFrame, or any Python object.

    Returns:
        A ``State`` instance whose ``.value`` assignment triggers subscribers.

    Example:
        text = hk.state("Ready")
        text.value = "Updated"
        hk.text(text)
    """
    return State(initial_value)

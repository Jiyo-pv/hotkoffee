import uuid
from typing import Any, List, Optional, Dict
from hotkoffee.core.state import State

class Component:
    """
    Base Component class for all HotKoffee UI widgets and layout containers.
    Handles unique ID assignment, reactive dependency registration, and rendering hooks.
    """
    _id_counter: int = 0

    def __init__(self, value: Any = None, id: Optional[str] = None, register: bool = True, **kwargs):
        """Creates a component, binds reactive inputs, and optionally registers it."""
        Component._id_counter += 1
        self.id: str = id or f"hk_{self.__class__.__name__.lower()}_{Component._id_counter}_{uuid.uuid4().hex[:4]}"
        self.raw_value: Any = value
        self.kwargs: Dict[str, Any] = kwargs
        self.children: List['Component'] = []
        self._states: List[State] = []
        
        # Track state dependencies passed in value, lists/tuples, or kwargs
        self._bind_state(value)
        for val in kwargs.values():
            self._bind_state(val)

        if register:
            # Register self with current layout container context if present
            from hotkoffee.core.app import get_app
            get_app().register_component(self)

    def _bind_state(self, val: Any) -> None:
        """Subscribes this component to reactive state changes (including nested in tuples/lists)."""
        if isinstance(val, State) and val not in self._states:
            self._states.append(val)
            val.subscribe(self._on_state_changed)
        elif isinstance(val, (list, tuple)):
            for item in val:
                self._bind_state(item)
        elif isinstance(val, dict):
            for item in val.values():
                self._bind_state(item)

    def _on_state_changed(self, new_value: Any) -> None:
        """Callback invoked whenever a subscribed State changes."""
        from hotkoffee.core.app import get_app
        get_app().on_component_state_changed(self)

    def get_current_value(self) -> Any:
        """Evaluates value if it's a State, callable, or raw value."""
        val = self.raw_value
        if isinstance(val, State):
            return val.value
        elif callable(val):
            return val()
        return val

    def add_child(self, child: 'Component') -> None:
        """Add a child component (for container layouts)."""
        self.children.append(child)

    def render_html(self) -> str:
        """Renders the HTML string for this component."""
        return f'<div id="{self.id}" class="hk-widget">{self.get_current_value()}</div>'

    def get_update_payload(self) -> Dict[str, Any]:
        """Returns WS update payload for client-side patching."""
        return {
            "type": "update",
            "payload": {
                "id": self.id,
                "html": self.render_html()
            }
        }

    def __enter__(self):
        """Context manager entry for containers."""
        from hotkoffee.core.app import get_app
        get_app().push_container(self)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit for containers."""
        from hotkoffee.core.app import get_app
        get_app().pop_container()

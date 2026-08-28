import asyncio
import html
from typing import Dict, List, Optional, Callable, Any
import threading

DEFAULT_ROOT_TITLE = "Home Dashboard"

class Application:
    """Global application registry for HotKoffee components and state updates.

    The application manages the active component tree, layout context, theme
    values, and the update listeners used for browser synchronization.
    """
    _instance: Optional['Application'] = None

    def __init__(self):
        """Initialize application state and registries.

        This includes the component registry, root render order, theme config,
        and the WebSocket update listener list.
        """
        self.title_component: Optional[Any] = None
        self.theme_config: Dict[str, str] = {}
        self.root_components: List[Any] = []
        self.components: Dict[str, Any] = {}
        self.container_stack: List[Any] = []
        self._update_listeners: List[Callable[[Any], None]] = []
        self._lock = threading.Lock()
        self.loop: Optional[asyncio.AbstractEventLoop] = None
        

    @classmethod
    def get_instance(cls) -> 'Application':
        """Return the singleton application instance for the current process."""
        if cls._instance is None:
            cls._instance = Application()
        return cls._instance

    def register_component(self, component: Any) -> None:
        """Register a component in the active layout or as a root component.

        Args:
            component: Component instance to register.
        """
        with self._lock:
            self.components[component.id] = component
            if self.container_stack:
                self.container_stack[-1].add_child(component)
            else:
                self.root_components.append(component)

    def set_title(self, component: Any) -> None:
        """Set or replace the app title component.

        Args:
            component: Title component instance.
        """
        with self._lock:
            if self.title_component is not None:
                self.components.pop(self.title_component.id, None)
            self.title_component = component
            self.components[component.id] = component

    def push_container(self, container: Any) -> None:
        """Push a layout container onto the active context stack.

        Args:
            container: Layout container instance.
        """
        self.container_stack.append(container)

    def pop_container(self) -> None:
        """Pop the active layout container from the context stack."""
        if self.container_stack:
            self.container_stack.pop()

    def on_component_state_changed(self, component: Any) -> None:
        """Broadcast an update payload for a component whose state changed.

        Args:
            component: Component instance whose value changed.
        """
        payload = component.get_update_payload()
        self.broadcast_update(payload)

    def register_update_listener(self, listener: Callable[[Any], None]) -> None:
        """Register a callback for app update events.

        Args:
            listener: Function receiving the payload sent to the browser.
        """
        if listener not in self._update_listeners:
            self._update_listeners.append(listener)

    def unregister_update_listener(self, listener: Callable[[Any], None]) -> None:
        """Remove a registered update listener.

        Args:
            listener: Listener to remove.
        """
        if listener in self._update_listeners:
            self._update_listeners.remove(listener)

    def broadcast_update(self, payload: Dict[str, Any]) -> None:
        """Send a payload to all registered update listeners.

        Args:
            payload: Browser update payload to forward.
        """
        for listener in list(self._update_listeners):
            try:
                listener(payload)
            except Exception as e:
                print(f"[HotKoffee App Broadcast Error] {e}")

    def dispatch_event(self, event_type: str, component_id: str, data: Any = None) -> None:
        """Dispatch a UI event from the browser to the matching component.

        Args:
            event_type: Event name such as "click" or "input".
            component_id: ID of the component receiving the event.
            data: Optional payload data attached to the event.
        """
        component = self.components.get(component_id)
        if component and hasattr(component, "handle_event"):
            component.handle_event(event_type, data)

    def render_full_app(self) -> str:
        """Render all root-level component HTML into a single page string.

        Returns:
            HTML string containing the active app layout and theme styles.
        """
        from hotkoffee.core.config import config_to_style
        html_chunks = []
        html_chunks.append(config_to_style(self.theme_config))
        if self.title_component is not None:
            html_chunks.append(self.title_component.render_html())
        else:
            title = html.escape(DEFAULT_ROOT_TITLE)
            html_chunks.append(f'<div class="hk-widget hk-title hk-root-title">{title}</div>')
        for comp in self.root_components:
            html_chunks.append(comp.render_html())
        return "\n".join(html_chunks)

    def reset(self) -> None:
        """Reset the application state for a clean, testable app instance."""
        with self._lock:
            self.title_component = None
            self.theme_config.clear()
            self.root_components.clear()
            self.components.clear()
            self.container_stack.clear()
            self._update_listeners.clear()


def get_app() -> Application:
    """Return the active application singleton instance."""
    return Application.get_instance()

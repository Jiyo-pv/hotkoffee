import threading
from typing import Callable, Any

def run_background(fn: Callable, *args: Any, **kwargs: Any) -> threading.Thread:
    """Run a worker function in a daemon background thread.

    This is intended for long-running tasks such as polling APIs, reading sensor
    streams, listening for MQTT updates, or refreshing data in the background
    without blocking the user interface.

    Args:
        fn: Worker function to execute in the background thread.
        *args: Positional arguments passed to ``fn``.
        **kwargs: Keyword arguments passed to ``fn``.

    Returns:
        A started daemon ``threading.Thread`` object.

    Example:
        def poll_sensors():
            while True:
                time.sleep(1)
                temp.value += 0.5

        hk.run_background(poll_sensors)
    """
    thread = threading.Thread(target=fn, args=args, kwargs=kwargs, daemon=True)
    thread.start()
    return thread

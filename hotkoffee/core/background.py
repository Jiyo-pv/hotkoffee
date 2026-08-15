import threading
from typing import Callable, Any

def run_background(fn: Callable, *args: Any, **kwargs: Any) -> threading.Thread:
    """
    Runs a function continuously or asynchronously in a daemon background thread.
    Useful for MQTT streams, polling sensors, live database feeds, etc.

    Args:
        fn (Callable): Worker function to execute in the background thread.
        *args: Positional arguments passed to fn.
        **kwargs: Keyword arguments passed to fn.

    Returns:
        threading.Thread: Started daemon Thread object.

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

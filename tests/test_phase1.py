import time
import hotkoffee as hk
from hotkoffee.core.state import state
from hotkoffee.core.component import Component
from hotkoffee.core.background import run_background

def test_phase1():
    # 1. State creation & reactivity test
    s = state(10)
    assert s.value == 10

    updates = []
    s.subscribe(lambda val: updates.append(val))

    s.value = 20
    assert s.value == 20
    assert updates == [20]

    # 2. Component binding test
    comp = Component(value=s)
    assert comp.get_current_value() == 20

    # 3. Background runner test
    bg_result = []
    def bg_task():
        bg_result.append("started")
        time.sleep(0.1)
        bg_result.append("done")

    t = run_background(bg_task)
    t.join(timeout=1.0)
    assert bg_result == ["started", "done"]

    print("Phase 1 test PASSED!")

if __name__ == "__main__":
    test_phase1()

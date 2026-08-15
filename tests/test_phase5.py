import os
import pandas as pd
import hotkoffee as hk

def test_phase5_csv():
    test_csv_path = "tests/temp_test.csv"
    if os.path.exists(test_csv_path):
        os.remove(test_csv_path)

    # 1. Create sample dataframe and state table
    df = pd.DataFrame({"Item": ["Espresso", "Latte"], "Price": [3.5, 4.5]})
    tbl_state = hk.state(df)
    tbl = hk.table(tbl_state)

    # 2. Append streaming row
    tbl.append({"Item": "Cappuccino", "Price": 4.0})
    assert len(tbl_state.value) == 3
    assert tbl_state.value.iloc[-1]["Item"] == "Cappuccino"

    # 3. Edit cell
    tbl.handle_event("cell_edit", {"row": 0, "col": 1, "value": 3.75})
    assert tbl_state.value.iloc[0]["Price"] == 3.75

    # 4. Save to CSV
    hk.save_csv(tbl_state, test_csv_path)
    assert os.path.exists(test_csv_path)

    # 5. Read CSV back
    loaded_state = hk.read_csv(test_csv_path)
    assert len(loaded_state.value) == 3
    assert loaded_state.value.iloc[0]["Item"] == "Espresso"

    if os.path.exists(test_csv_path):
        os.remove(test_csv_path)

    print("Phase 5 CSV management test PASSED!")

if __name__ == "__main__":
    test_phase5_csv()

import pandas as pd
import hotkoffee as hk

def test_table_add_delete_rows():
    hk.get_app().reset()

    df = pd.DataFrame([{"Name": "Item 1", "Price": 10}])
    tbl_state = hk.state(df)
    tbl = hk.table(tbl_state, editable=True)

    # 1. Add row
    tbl.handle_event("add_row")
    assert len(tbl_state.value) == 2

    # 2. Add another row
    tbl.handle_event("add_row")
    assert len(tbl_state.value) == 3

    # 3. Delete row
    tbl.handle_event("delete_row")
    assert len(tbl_state.value) == 2

    print("Table add/delete rows test PASSED!")

def test_table_delete_middle_row():
    hk.get_app().reset()

    df = pd.DataFrame([
        {"Name": "Item 1", "Price": 10},
        {"Name": "Item 2", "Price": 20},
        {"Name": "Item 3", "Price": 30},
    ])
    tbl_state = hk.state(df)
    tbl = hk.table(tbl_state, editable=True)

    tbl.handle_event("delete_row", {"row": 1})

    assert list(tbl_state.value["Name"]) == ["Item 1", "Item 3"]
    assert len(tbl_state.value) == 2

def test_editable_table_renders_row_remove_buttons():
    hk.get_app().reset()

    df = pd.DataFrame([{"Name": "Item 1"}, {"Name": "Item 2"}])
    tbl = hk.table(df, editable=True)
    html = tbl.render_html()

    assert "table-row-del" in html
    assert 'data-row-index="0"' in html
    assert 'data-row-index="1"' in html

if __name__ == "__main__":
    test_table_add_delete_rows()
    test_table_delete_middle_row()
    test_editable_table_renders_row_remove_buttons()

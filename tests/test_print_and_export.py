import os
import pandas as pd
import hotkoffee as hk

def test_print_and_export():
    hk.get_app().reset()

    # 1. Test print_button instantiation
    pbtn = hk.print_button("🖨️ Print Dashboard")
    assert "hk-print-btn" in pbtn.render_html()
    assert "Print Dashboard" in pbtn.render_html()

    # 2. Test exportable table
    df = pd.DataFrame([{"Product": "Coffee", "Price": 5.0}])
    export_file = "tests/temp_export.csv"
    if os.path.exists(export_file):
        os.remove(export_file)

    tbl = hk.table(df, editable=True, exportable=True, save_path=export_file)
    html_out = tbl.render_html()
    assert "table-btn-save" in html_out
    assert "Save CSV" in html_out

    # 3. Test handle_event("save_csv")
    tbl.handle_event("save_csv")
    assert os.path.exists(export_file)

    if os.path.exists(export_file):
        os.remove(export_file)

    print("Print button and Exportable CSV table test PASSED!")

if __name__ == "__main__":
    test_print_and_export()

import hotkoffee as hk

def test_auto_table_schema_detection():
    hk.get_app().reset()

    # 1. Create table with no initial data/schema
    tbl = hk.table(max_rows=3)

    # 2. Append first dict record: auto-detect schema ["temp", "humidity"]
    tbl.append({"temp": 21.5, "humidity": 40})
    df1 = tbl._get_dataframe()
    assert list(df1.columns) == ["temp", "humidity"]
    assert len(df1) == 1
    assert df1.iloc[0]["temp"] == 21.5

    # 3. Append record with new field "pressure": auto-extend schema to ["temp", "humidity", "pressure"]
    tbl.append({"temp": 22.0, "humidity": 41, "pressure": 1013})
    df2 = tbl._get_dataframe()
    assert list(df2.columns) == ["temp", "humidity", "pressure"]
    assert len(df2) == 2
    # Row 0 should be backfilled with None for "pressure"
    assert df2.iloc[0]["pressure"] is None or str(df2.iloc[0]["pressure"]) in ("None", "nan")

    # 4. Append record with missing fields: graceful None backfill
    tbl.append({"temp": 23.0})
    df3 = tbl._get_dataframe()
    assert len(df3) == 3
    assert df3.iloc[2]["humidity"] is None or str(df3.iloc[2]["humidity"]) in ("None", "nan")

    # 5. Test max_rows cap (max_rows=3): next append drops oldest row
    tbl.append({"temp": 24.0, "humidity": 45})
    df4 = tbl._get_dataframe()
    assert len(df4) == 3 # Capped at 3 rows
    assert df4.iloc[0]["temp"] == 22.0 # Oldest row (temp=21.5) dropped

    print("Auto-detecting table schema test PASSED!")

if __name__ == "__main__":
    test_auto_table_schema_detection()

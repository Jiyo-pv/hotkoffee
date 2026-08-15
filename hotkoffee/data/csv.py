import os
from typing import Any
import pandas as pd
from hotkoffee.core.state import State
from hotkoffee.widgets.table import TableWidget

def read_csv(path: str, as_state: bool = True) -> Any:
    """
    Reads a CSV file into a pandas DataFrame or reactive hk.state() wrapper.

    Args:
        path (str): File path to CSV file.
        as_state (bool): If True (default), wraps DataFrame in reactive hk.state().

    Returns:
        State | pd.DataFrame: Reactive state holding DataFrame, or raw DataFrame.

    Example:
        inventory_state = hk.read_csv("inventory.csv")
        hk.table(inventory_state, editable=True)
    """
    if not os.path.exists(path):
        df = pd.DataFrame()
    else:
        df = pd.read_csv(path)

    if as_state:
        return State(df)
    return df

def save_csv(data_source: Any, path: str) -> None:
    """
    Saves a TableWidget, State, pandas DataFrame, or list of dicts to a CSV file.

    Args:
        data_source: TableWidget instance, reactive State, pd.DataFrame, or list of dicts.
        path (str): Output CSV file destination path.

    Example:
        hk.save_csv(table_state, "inventory.csv")
    """
    df = None
    if isinstance(data_source, TableWidget):
        df = data_source._get_dataframe()
    elif isinstance(data_source, State):
        val = data_source.value
        if isinstance(val, pd.DataFrame):
            df = val
        elif isinstance(val, list):
            df = pd.DataFrame(val)
    elif isinstance(data_source, pd.DataFrame):
        df = data_source
    elif isinstance(data_source, list):
        df = pd.DataFrame(data_source)

    if df is not None:
        df.to_csv(path, index=False)
        print(f"[HotKoffee Data] Saved CSV successfully to {path}")
    else:
        raise ValueError(f"Unsupported data source type for save_csv: {type(data_source)}")

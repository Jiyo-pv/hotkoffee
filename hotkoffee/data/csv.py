import os
from typing import Any
import pandas as pd
from hotkoffee.core.state import State
from hotkoffee.widgets.table import TableWidget

def read_csv(path: str, as_state: bool = True) -> Any:
    """Load a CSV file into a DataFrame or a reactive State.

    Args:
        path: Filesystem path to the CSV file.
        as_state: If True, wrap the DataFrame in a reactive State.

    Returns:
        Either a State containing the DataFrame or a raw pandas DataFrame.

    Example:
        inventory = hk.read_csv("inventory.csv")
        hk.table(inventory, editable=True)
    """
    if not os.path.exists(path):
        df = pd.DataFrame()
    else:
        df = pd.read_csv(path)

    if as_state:
        return State(df)
    return df

def save_csv(data_source: Any, path: str) -> None:
    """Save table data to a CSV file.

    Args:
        data_source: A TableWidget, State, DataFrame, or list of dicts.
        path: Destination CSV path.

    Raises:
        ValueError: If the supplied data source type is unsupported.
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

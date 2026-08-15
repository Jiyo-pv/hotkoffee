import html
from typing import Any, List, Dict, Optional
import pandas as pd
from hotkoffee.core.component import Component
from hotkoffee.core.state import State

class TableWidget(Component):
    """
    Live data table widget with auto-schema detection, inline editing, CSV export, and row capping.

    Attributes:
        editable (bool): Whether cells can be edited inline in the browser.
        max_rows (int | None): Maximum number of rows before oldest are dropped on append.
        exportable (bool): Whether a '💾 Save CSV' button appears in the toolbar.
        save_path (str): Suggested filename for browser CSV export.
    """
    def __init__(
        self,
        value: Any = None,
        editable: bool = True,
        max_rows: Optional[int] = None,
        exportable: bool = False,
        save_path: str = "table_export.csv",
        **kwargs
    ):
        """Creates a table widget backed by a DataFrame-compatible value."""
        self.editable = editable
        self.max_rows = max_rows
        self.exportable = exportable
        self.save_path = save_path
        self._col_types: Dict[str, type] = {}
        super().__init__(value, **kwargs)
        self._update_col_types(self._get_dataframe())

    @property
    def df(self) -> pd.DataFrame:
        """
        The current table contents as a pandas DataFrame (read-only snapshot).

        Example:
            tbl = hk.table(max_rows=100)

            # Read the live data at any point
            print(tbl.df.describe())
            print(tbl.df.tail(5))

            # Save a snapshot manually
            tbl.df.to_csv("snapshot.csv", index=False)

            # Feed into a chart
            avg = tbl.df["temp"].mean()
        """
        return self._get_dataframe()

    def _get_dataframe(self) -> pd.DataFrame:
        """Internal: normalises raw_value to a DataFrame. Use .df property instead."""
        val = self.get_current_value()
        if isinstance(val, pd.DataFrame):
            return val
        elif isinstance(val, list):
            if val and isinstance(val[0], dict):
                return pd.DataFrame(val)
            elif val and isinstance(val[0], (list, tuple)):
                headers = [f"Col {i+1}" for i in range(len(val[0]))]
                return pd.DataFrame(val, columns=headers)
            else:
                return pd.DataFrame(val, columns=["Value"])
        elif isinstance(val, dict):
            return pd.DataFrame([val])
        return pd.DataFrame()

    def _infer_column_type(self, df: pd.DataFrame, col_name: str) -> type:
        """Returns the first non-empty value type seen for a column."""
        if col_name in self._col_types:
            return self._col_types[col_name]
        if col_name in df.columns:
            for val in df[col_name].dropna():
                if val != "" and val is not None:
                    col_type = type(val)
                    self._col_types[col_name] = col_type
                    return col_type
        return str

    def _update_col_types(self, df: pd.DataFrame) -> None:
        """Refreshes cached column types from the provided DataFrame."""
        for col in df.columns:
            self._infer_column_type(df, col)

    def append(self, row: Any) -> None:
        """
        Appends a new row to the table with auto-schema detection, column extension, and max_rows capping.

        Args:
            row: One of:
                - dict  → keys become/extend columns; missing keys filled with None.
                - list/tuple → appended positionally to existing columns.
                - scalar → appended to a single 'Value' column.

        Behaviour:
            - If the table has no columns yet (auto-detect mode), columns are derived
              from the first dict's keys in insertion order.
            - If a dict contains a key not yet in the schema, a new column is added and
              all previous rows are backfilled with None for that column.
            - If max_rows is set, the oldest rows are dropped to stay within the limit.

        Example:
            tbl = hk.table(max_rows=50)
            tbl.append({"sensor": "A", "temp": 22.4})
            tbl.append({"sensor": "B", "temp": 23.1, "humidity": 45.0})  # adds 'humidity' column
        """
        df = self._get_dataframe().copy()

        if isinstance(row, dict):
            row_keys = list(row.keys())
            if len(df.columns) == 0:
                cols = row_keys
                df = pd.DataFrame(columns=cols)
            else:
                current_cols = list(df.columns)
                for key in row_keys:
                    if key not in current_cols:
                        current_cols.append(key)
                        df[key] = None
                cols = current_cols

            full_row = {col: row.get(col, None) for col in cols}
            new_df = pd.concat([df, pd.DataFrame([full_row])], ignore_index=True)
        elif isinstance(row, (list, tuple)):
            if len(df.columns) == 0:
                cols = [f"Col {i+1}" for i in range(len(row))]
                df = pd.DataFrame(columns=cols)
            new_df = pd.concat([df, pd.DataFrame([row], columns=df.columns)], ignore_index=True)
        else:
            if len(df.columns) == 0:
                df = pd.DataFrame(columns=["Value"])
            new_df = pd.concat([df, pd.DataFrame([{"Value": row}])], ignore_index=True)

        if self.max_rows is not None and len(new_df) > self.max_rows:
            new_df = new_df.iloc[-self.max_rows:].reset_index(drop=True)

        self._update_col_types(new_df)

        if isinstance(self.raw_value, State):
            self.raw_value.value = new_df
        else:
            self.raw_value = new_df
            self._on_state_changed(new_df)

    def handle_event(self, event_type: str, data: Any = None) -> None:
        """
        Dispatches browser-originated table events.

        Args:
            event_type: One of:
                - 'cell_edit'  — user edited a cell inline; data={'row': int, 'col': int, 'value': str}.
                - 'add_row'    — user clicked '+ Add Row' toolbar button.
                - 'delete_row' — user removed a row; data={'row': int} deletes that row,
                                 while no row keeps the old behaviour of deleting the last row.
                - 'save_csv'   — programmatic server-side CSV save; data={'path': str}.
            data (dict, optional): Payload from the browser event.
        """
        df = self._get_dataframe().copy()

        if event_type == "cell_edit" and data:
            row_idx = data.get("row")
            col_idx = data.get("col")
            val = data.get("value")
            if row_idx is not None and col_idx is not None and 0 <= row_idx < len(df) and 0 <= col_idx < len(df.columns):
                col_name = df.columns[col_idx]
                target_type = self._infer_column_type(df, col_name)
                try:
                    if target_type in (int, float):
                        typed_val = target_type(val)
                    else:
                        typed_val = val
                except (ValueError, TypeError):
                    typed_val = val

                df.iloc[row_idx, col_idx] = typed_val
                if isinstance(self.raw_value, State):
                    self.raw_value.value = df
                else:
                    self.raw_value = df
                    self._on_state_changed(df)

        elif event_type == "add_row":
            new_row = {col: "" for col in df.columns} if not df.empty else {"Col 1": ""}
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            if self.max_rows is not None and len(df) > self.max_rows:
                df = df.iloc[-self.max_rows:].reset_index(drop=True)
            if isinstance(self.raw_value, State):
                self.raw_value.value = df
            else:
                self.raw_value = df
                self._on_state_changed(df)

        elif event_type == "delete_row":
            if not df.empty:
                row_idx = data.get("row") if data else None
                if row_idx is None:
                    row_idx = len(df) - 1
                try:
                    row_idx = int(row_idx)
                except (TypeError, ValueError):
                    return
                if not 0 <= row_idx < len(df):
                    return
                df = df.drop(df.index[row_idx]).reset_index(drop=True)
                if isinstance(self.raw_value, State):
                    self.raw_value.value = df
                else:
                    self.raw_value = df
                    self._on_state_changed(df)

        elif event_type == "save_csv":
            path = (data.get("path") if data else None) or self.save_path
            from hotkoffee.data.csv import save_csv
            save_csv(df, path)

    def render_html(self) -> str:
        """Renders the table, optional edit controls, and toolbar as browser HTML."""
        df = self._get_dataframe()
        editable_attr = 'contenteditable="true"' if self.editable else ''

        headers_html = "".join([f"<th>{html.escape(str(col))}</th>" for col in df.columns])
        if self.editable:
            headers_html += '<th class="hk-table-actions-header" aria-label="Row actions"></th>'
        
        rows_html_list = []
        for idx, row in df.iterrows():
            cells = "".join([f'<td {editable_attr}>{" " if pd.isna(val) or val is None else html.escape(str(val))}</td>' for val in row])
            if self.editable:
                cells += (
                    '<td class="hk-table-actions">'
                    f'<button class="table-row-btn table-row-del" data-table-id="{self.id}" '
                    f'data-row-index="{idx}" aria-label="Remove row {idx + 1}" title="Remove row">-</button>'
                    '</td>'
                )
            rows_html_list.append(f"<tr>{cells}</tr>")
        rows_html = "".join(rows_html_list)

        toolbar_html = ""
        if self.editable or self.exportable:
            toolbar_btns = []
            if self.editable:
                toolbar_btns.append(f'<button class="table-btn table-btn-add" data-table-id="{self.id}">+ Add Row</button>')
                toolbar_btns.append(f'<button class="table-btn table-btn-del" data-table-id="{self.id}">- Remove Row</button>')
            if self.exportable:
                toolbar_btns.append(f'<button class="table-btn table-btn-save" data-table-id="{self.id}" data-save-path="{self.save_path}">💾 Save CSV</button>')
            toolbar_html = f'<div class="table-toolbar">{"".join(toolbar_btns)}</div>'

        return (
            f'<div id="{self.id}" class="hk-widget hk-table-wrapper">'
            f'<table class="hk-table" data-hk-table-id="{self.id}">'
            f'<thead><tr>{headers_html}</tr></thead>'
            f'<tbody>{rows_html}</tbody>'
            f'</table>'
            f'{toolbar_html}'
            f'</div>'
        )

def table(
    dataframe_or_list: Any = None,
    editable: bool = True,
    max_rows: Optional[int] = None,
    exportable: bool = False,
    save_path: str = "table_export.csv",
    **kwargs
) -> TableWidget:
    """
    Renders a data table with auto-schema detection, inline editing, export to CSV, and row capping.

    Args:
        dataframe_or_list: Initial DataFrame, list of dicts, or None for auto-detect schema mode.
        editable (bool): Whether table cells are editable inline (default True).
        max_rows (int, optional): Maximum row cap before dropping oldest rows during appends.
        exportable (bool): If True, adds a 'Save CSV' button to the table toolbar.
        save_path (str): Suggested filename for browser CSV export, and fallback path
            for programmatic handle_event("save_csv") calls.

    Example:
        hk.table(df, editable=True, exportable=True, save_path="inventory.csv")
    """
    return TableWidget(
        dataframe_or_list,
        editable=editable,
        max_rows=max_rows,
        exportable=exportable,
        save_path=save_path,
        **kwargs
    )

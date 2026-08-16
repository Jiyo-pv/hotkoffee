import html
from typing import Any, List, Dict, Optional
import pandas as pd
from hotkoffee.core.component import Component
from hotkoffee.core.state import State

class TableWidget(Component):
    """Editable data table for dashboard-style data views.

    The widget accepts DataFrames, lists, or dictionaries and can expand schema
    automatically as rows are appended. It also supports browser-side edits and
    CSV export.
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
        """Create a table widget.

        Args:
            value: Table data source such as a DataFrame, list of dicts, or State.
            editable: If True, allow inline editing and row actions.
            max_rows: Optional cap on the number of rows retained.
            exportable: If True, include a CSV export button in the toolbar.
            save_path: Default file name used for CSV export.
            **kwargs: Extra component arguments.
        """
        self.editable = editable
        self.max_rows = max_rows
        self.exportable = exportable
        self.save_path = save_path
        self._col_types: Dict[str, type] = {}
        super().__init__(value, **kwargs)
        self._update_col_types(self._get_dataframe())

    @property
    def df(self) -> pd.DataFrame:
        """Return the current table contents as a pandas DataFrame."""
        return self._get_dataframe()

    def _get_dataframe(self) -> pd.DataFrame:
        """Normalize the current value into a DataFrame for table operations."""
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
        """Infer the likely data type for a column from its contents."""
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
        """Refresh the cached type lookup for each DataFrame column."""
        for col in df.columns:
            self._infer_column_type(df, col)

    def append(self, row: Any) -> None:
        """Append a row to the table and update the live view.

        Args:
            row: A dict, list/tuple, or scalar value.

        Example:
            tbl = hk.table(max_rows=50)
            tbl.append({"sensor": "A", "temp": 22.4})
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
        """Handle browser-driven edits and controls for the table.

        Args:
            event_type: Event name such as "cell_edit", "add_row", "delete_row",
                or "save_csv".
            data: Payload containing row, column, or file information.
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
        """Render the table as HTML with optional toolbar actions."""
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
    """Create a table widget.

    Widget:
        TableWidget (editable dashboard data table).

    Accepted values:
        dataframe_or_list may be a pandas DataFrame, list of dicts/lists,
        single dict, or ``State`` containing one of those.

    Common options:
        editable: Enable inline cell editing and row actions.
        max_rows: Keep only the newest N rows when appending.
        exportable: Show CSV export button.
        save_path: Default CSV output path for export.

    Returns:
        TableWidget: Registered table component.

    Example:
        hk.table(data, editable=True, exportable=True, save_path="inventory.csv")
    """
    return TableWidget(
        dataframe_or_list,
        editable=editable,
        max_rows=max_rows,
        exportable=exportable,
        save_path=save_path,
        **kwargs
    )

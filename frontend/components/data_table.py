import dash_ag_grid as dag
import pandas as pd
from dash import dash_table
from pandas.api.types import is_datetime64_any_dtype, is_numeric_dtype


def get_dash_type(dtype):
    """
    Convert a pandas dtype into an AG Grid column type.

    Args:
        dtype: Pandas column dtype.

    Returns:
        str: AG Grid compatible column type. One of:
            - "numeric"
            - "datetime"
            - "text"
    """

    if is_numeric_dtype(dtype):
        return "numeric"
    elif is_datetime64_any_dtype(dtype):
        return "datetime"
    return "text"


def get_data_table(
        df: pd.DataFrame, 
        display_columns: list[str]=[], 
        presentation: dict = {}, 
        id: str = "data-table", 
        columns_label: list[str] = [], 
        column_mapping: list[dict]=None, 
        sort_model: list[dict]=None,
        ) -> dash_table.DataTable: 
    """
    Create an AG Grid table from a pandas DataFrame.
 
    Generates column definitions automatically when none are supplied
    and configures common grid features such as filtering, sorting,
    pagination, and row animations.
 
    Args:
        df (pd.DataFrame): Data to display.
        display_columns (list[str], optional): Columns to include in
            the table. Used when generating column definitions.
        presentation (dict, optional): Mapping of column names to
            custom presentation types.
        id (str, optional): Dash component ID.
        columns_label (list[str], optional): Display names for columns.
        column_mapping (list[dict], optional): Predefined AG Grid
            column definitions.
        sort_model (list[dict], optional): Default AG Grid sorting
            configuration.
 
    Returns:
        dag.AgGrid: Configured AG Grid table component.
    """


    if df.empty:
        data = []
        if not column_mapping:
            column_mapping = []
    else:
        if not column_mapping:
            column_mapping = get_column_mapping(display_columns, df, presentation, columns_label)
        data = df.to_dict(orient='records')
        
    return dag.AgGrid(
        id=id,
        rowData=data,
        columnDefs=column_mapping,
        dashGridOptions={'domLayout': 'autoHeight', 'pagination': True, 'animateRows': True, 'sortModel': sort_model, 'paginationPageSize': 20},
        defaultColDef={"filter": True, "sortable": True, "floatingFilter": True},
        style={"height": None}, 
    )


def get_column_mapping( display_columns, df: pd.DataFrame=None, presentation={}, columns_label=[]):
    """
    Generate AG Grid column definitions from a DataFrame.

    Creates column metadata including display names, inferred column
    types, filter configuration, and optional presentation settings.

    Args:
        display_columns (list[str]): Columns to include.
        df (pd.DataFrame, optional): Source DataFrame used for type
            inference.
        presentation (dict, optional): Mapping of column names to
            AG Grid presentation settings.
        columns_label (list[str], optional): Display labels corresponding
            to the provided columns.

    Returns:
        list[dict]: AG Grid column definitions.
    """
    
    column_mapping = []

    if not isinstance(df, pd.DataFrame):
        df = pd.DataFrame([])
        print("WARNING: get_column_mapping - the input df is not a pd.DataFrame", df)

    if columns_label:
        for column, display in zip(display_columns, columns_label):
                mapping = {
                    "field": column, 
                    "headerName": display, 
                    "type": get_dash_type(df[column].dtype) if not df.empty else "text", 
                }
        
                presentation_type = presentation.get(column)
                if presentation_type:
                    mapping["presentation"] = presentation_type

                if mapping["type"] == "text":
                    mapping["filter"] = "agTextColumnFilter"
        
                column_mapping.append(mapping)
    else:
        for column in display_columns:
            mapping = {
                "field": column, 
                "headerName": column, 
                "type": get_dash_type(df[column].dtype) if not df.empty else "text", 
            }
    
            presentation_type = presentation.get(column)
            if presentation_type:
                mapping["presentation"] = presentation_type

            if mapping["type"] == "text":
                mapping["filter"] = "agTextColumnFilter"
                    
            column_mapping.append(mapping)
    
    return column_mapping
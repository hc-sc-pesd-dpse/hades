import dash_ag_grid as dag
import pandas as pd
from dash import dash_table
from pandas.api.types import is_datetime64_any_dtype, is_numeric_dtype


def get_dash_type(dtype):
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
import pandas as pd
from dash import dash_table
from pandas.api.types import is_datetime64_any_dtype, is_numeric_dtype

def get_dash_type(dtype):
    if is_numeric_dtype(dtype):
        return "numeric"
    elif is_datetime64_any_dtype(dtype):
        return "datetime"
    return "text"

def get_data_table(df: pd.DataFrame, page_size: int=20, display_columns: list[str]=[], presentation: dict = {}, id: str = "data-table", columns_label: list[str] = [], column_mapping: list[dict]=None, sort_column_id: str = "", page_count: int=1) -> dash_table.DataTable: 

    default_sort = [dict(column_id=sort_column_id, direction='desc')]


    if df.empty:
        data = []
        print("Empty dataframe")
        if not column_mapping:
            column_mapping = []
    else:
        if not column_mapping:
            column_mapping = get_column_mapping(display_columns, df, presentation, columns_label)
        data = df.to_dict(orient='records')
        
    return dash_table.DataTable(
        id=id,
        data=data,
        columns=column_mapping,
        page_current=0,
        page_count=page_count,
        #page_size=page_size,
        page_action='native',
        filter_action='native', # FIXME: filter by getting filtered list of articles from backend
        filter_options={'case': 'insensitive'},
        selected_rows=[],
        selected_row_ids=[],
        sort_action='native',
        sort_by=default_sort,
        style_cell={'textAlign': 'left'},
        style_data={
            'whiteSpace': 'normal',
            'height': 'auto',
            'lineHeight': '15px',
        },
        row_selectable='single',
        markdown_options={
            "html": True, 
            "link_target": "_blank"
        }
    )

def get_column_mapping( display_columns, df: pd.DataFrame=None, presentation={}, columns_label=[]):
    column_mapping = []

    if not isinstance(df, pd.DataFrame):
        df = pd.DataFrame([])
        print("WARNING: get_column_mapping - the input df is not a pd.DataFrame", df)

    if columns_label:
        for column, display in zip(display_columns, columns_label):
                mapping = {
                    "id": column, 
                    "name": display, 
                    "type": get_dash_type(df[column].dtype) if not df.empty else "text", 
                }
        
                presentation_type = presentation.get(column)
                if presentation_type:
                    mapping["presentation"] = presentation_type
        
                column_mapping.append(mapping)
    else:
        for column in display_columns:
            mapping = {
                "id": column, 
                "name": column, 
                "type": get_dash_type(df[column].dtype) if not df.empty else "text", 
            }
    
            presentation_type = presentation.get(column)
            if presentation_type:
                mapping["presentation"] = presentation_type
    
            column_mapping.append(mapping)
    
    return column_mapping
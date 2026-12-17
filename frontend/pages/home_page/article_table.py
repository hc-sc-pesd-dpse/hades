from dash import dcc, html
import dash_bootstrap_components as dbc
from frontend.components import data_table
import pandas as pd



TABLE_COLUMNS = [
    {
        "field": "id", 
        "hide": True, 
        "filter": True
    },
    {
        "field": "title",
        "headerName": "Title",
        "type": "text",
        "cellRenderer": "markdown",
        "flex": 4,
        "wrapText": True,
        "autoHeight": True,
    },
    {
        "field": "year",
        "headerName": "Year",
        "type": "numeric",
        'filter': 'agNumberColumnFilter',
        'filterParams': {
            'buttons': ["apply", "clear"],
            'filterOptions': ['equals', 'greaterThanOrEqual', 'lessThanOrEqual', 'inRange', 'blank'],
            'maxNumConditions': 50
        
        },
        "flex": 1
    },
    {
        "field": "journal",
        "headerName": "Journal",
        "type": "text",
        "flex": 2
    },
    {
        "field": "identifiers",
        "headerName": "Identifiers",
        "type": "text",
        "cellRenderer": "markdown",
        "flex": 1,
        'filter': False,
        'sortable': False,
        'linkTarget': '_blank'
    },
]


SORT_MODEL = [
    {"colId": "title", "sort": "asc", 'sortIndex': 1},
    {"colId": "year", "sort": "desc", 'sortIndex': 0}
]


def article_table():
    """
    Create the article results table component.

    Includes export controls, loading indicators, downloads,
    and the AG Grid used to display article search results.

    Returns:
        html.Div: Configured article table section.
    """

    data = pd.DataFrame([])

    table_div = dcc.Loading(
        children=[
            dcc.Store(id="loading-table-data"),
            html.Div(id="document-table-div", style={"minHeight": "200px"}, children=[
                dcc.Download(id="download-xlsx"),
                dcc.Download(id="download-filtered-xlsx"),
                dcc.Download(id="download-json"),
                dcc.Download(id="download-filtered-json"),
                dbc.Row([
                    dbc.Col(html.Span(id="document-table-message-span"), width="auto"),
                    dbc.Col(html.Div([
                        dbc.Button([html.I(className="fa-solid fa-download me-1"), html.Span("xlsx")], id="export-button", color="primary"),
                        dbc.Button([html.I(className="fa-solid fa-download me-1"), html.Span("Filtered xlsx")], id="export-filtered-button", color="primary"),
                        dbc.Button([html.I(className="fa-solid fa-download me-1"), html.Span("JSON")], id="export-json-button", color="primary"),
                        dbc.Button([html.I(className="fa-solid fa-download me-1"), html.Span("Filtered JSON")], id="export-filtered-json-button", color="primary"),
                    ], className="d-flex gap-2"), width="auto"),
                ], justify="between", className="mb-2"),
                data_table(data, column_mapping=TABLE_COLUMNS, id="document-table", sort_model=SORT_MODEL)
            ])
        ],
        type="graph",
        target_components={"loading-table-data": "data", 'document-table': 'rowData'})
    return html.Div(table_div)
from dash import dcc, html

import frontend.components.general.custom_components as du


def input_select(title, id):
    return du.multiselect_new(
        label=title, 
        id=id, 
        options=None
    )

def layout() -> html.Div:
    return html.Div([
        du.heading("Stats"),
        dcc.Tabs([
            dcc.Tab(label="Label Counts", value="label-counts"),
            dcc.Tab(label="NER Values", value="ner-counts")
        ], id="stats-tabs", value="label-counts"),
        html.Div(children=[
            dcc.Loading(children=html.Div(id="label-stats-table"), type="default")
        ])
       
    ])
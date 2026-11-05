from dash import dcc, html

import frontend.components.general.custom_components as du



def layout() -> html.Div:
    return html.Div([
        du.heading("Stats"),
        html.Div(children=[
            dcc.Loading(children=html.Div(id="label-stats-table"), type="default")
        ])
       
    ])
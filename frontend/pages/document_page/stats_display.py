from dash import dcc, html
import plotly.express as px

import frontend.components.general.custom_components as du


def layout() -> html.Div:
    return html.Div([
        du.heading("Stats"),
        html.Div(children=[
            dcc.Loading(children=html.Div(id="label-stats-div"), type="default")
        ])
       
    ])

def label_count_bar_chart(df) -> px.bar:

    return dcc.Graph(
        figure=px.bar(df, x="key", y="doc_count")
    )
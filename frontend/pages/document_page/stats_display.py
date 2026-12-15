from dash import dcc, html
import plotly.express as px

import frontend.components.general.custom_components as du


def layout() -> html.Div:
    return html.Div([
        du.heading("Stats"),
        html.Div(children=[
            dcc.Dropdown(id="doc-span-text-dropdown"),
            dcc.Loading(children=
                dcc.Graph(id="doc-span-text-barchart")
            , type="default")
        ])
       
    ])

def label_count_bar_chart(df) -> px.bar:
    """Create a bar chart showing document counts by label"""

    return dcc.Graph(
        figure=px.bar(df, x="key", y="doc_count")
    )
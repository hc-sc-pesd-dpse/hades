import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import dcc, html

from db.enums import NERLabels
from frontend.components.general.custom_components import heading, rowcol

PRESENT_LABELS = [
    NERLabels.SPECIES, NERLabels.ADVERSE_EFFECT, NERLabels.ENDPOINT
]

stats_alert = rowcol(dbc.Alert(dbc.Row([
    dbc.Col(html.P("x articles found (y unique) in z seconds on t time"), width=7, className='align-self-center'), 
    dbc.Col([
        dbc.Button(['Query Info ', dbc.Badge('1')], size='sm', id='query-info-btn'),
        dbc.Button(['Sub-Query Info ', dbc.Badge(-1)], size='sm', id='subquery-info-btn'),
        dbc.Button(['Fetch Info ', dbc.Badge(-1)], size='sm', id='fetch-info-btn'),
    ], width=5, className='d-grid gap-2 d-md-flex justify-content-md-end'),
])))

ner_histogram = dcc.Graph(figure=px.histogram(), id='ner-histogram')
year_histogram = dcc.Graph(figure=px.histogram(), id='year-histogram')

substance_summary = html.Div([
                        heading("Results"),
                        html.Div(id="status-alert-div", className="mb-2"),
                        dbc.Row([
                            dbc.Col([
                                html.H4("NER Labels"), 
                                dcc.Loading([ner_histogram, dcc.Store('loading-ner')], 
                                            style={"minHeight": "200px"}, 
                                            type='circle', 
                                            target_components={"loading-ner": "data"})
                            ], md=6),
                            dbc.Col([
                                html.H4("Publication Year"), 
                                dcc.Loading([year_histogram, dcc.Store('loading-year')], 
                                            style={"minHeight": "200px"}, 
                                            type='circle',
                                            target_components={"loading-year": "data"})
                            ], md=6)
                        ]), 
                        dcc.Tabs([
                            dcc.Tab(dcc.Loading(
                                    [dcc.Graph(figure=px.bar(), id=f'{label.value.lower()}-barchart'), dcc.Store(f'loading-{label.value.lower()}')], 
                                    target_components={f'loading-{label.value.lower()}': "data", f'{label.value.lower()}-barchart': "figure"}
                                    ), 
                                    label=label.value.replace("_", " ").title(), 
                                )
                            for label in PRESENT_LABELS 
                        ])
                    ], className="mb-3")
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import dcc, html
import dash_cytoscape as cyto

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

ner_barchart = dcc.Graph(figure=px.bar(), id='ner-barchart')
year_barchart = dcc.Graph(figure=px.bar(), id='year-barchart')

substance_summary = html.Div([
                        
                        heading("Results"),
                        html.Div(id="status-alert-div", className="mb-2"),
                        dbc.Row([
                            dbc.Col([
                                html.H4("NER Labels"), 
                                dcc.Loading([ner_barchart, dcc.Store('loading-ner')], 
                                            style={"minHeight": "200px"}, 
                                            type='circle', 
                                            target_components={"loading-ner": "data", "ner-barchart": "figure"})
                            ], md=6),
                            dbc.Col([
                                html.Div([
                                    html.H4("Publication Year"),
                                    dbc.Button("Clear Filter", id="clear-year-button", color="secondary")
                                ], className="d-flex justify-content-between align-items-center w-100"),
                                dcc.Loading([year_barchart, dcc.Store('loading-year')], 
                                            style={"minHeight": "200px"}, 
                                            type='circle',
                                            target_components={"loading-year": "data"})
                            ], md=6)
                        ]),

                        dbc.Row([
                            dbc.Col(dcc.Dropdown(id="span-text-dropdown"), width=10,),
                            dbc.Col(dbc.Button("Clear Filter", id="clear-span-button", color="secondary"), width=2)
                        ], justify="start", id="span-text-dropdown-div"),
                        
                        dcc.Loading([
                                dcc.Store('loading-span-text'),
                                dcc.Store('filtering-spans', data=[]),
                                dcc.Graph(figure=px.bar(), id='span-text-barchart'), 
                            ], 
                            style={"minHeight": "200px"}, 
                            type='graph',
                            target_components={'loading-span-text': "data", 'span-text-barchart': "figure"}
                        ), 

                        dcc.Loading([
                                dcc.Store('loading-cytoscape'),
                                dcc.Store("expanded-spans"),
                                html.Div(id="span-cytoscape", style={"minHeight": "200px"})
                                
                            ], style={"minHeight": "200px"},
                            type="cube", 
                            target_components={'loading-cytoscape': 'data', "span-cytoscape": "children",}
                        ),
                    ], className="mb-3 gap-2")


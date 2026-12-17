import dash_bootstrap_components as dbc
import plotly.express as px
from dash import Input, State, Output, callback, dcc, html

from db.enums import Doctype
from db.models import Substance
from frontend.components.general import custom_components as du

from .casrn_query import casrn_query
from .substance_info_card import substance_info_card

BAR_HEIGHT = "400px"


def get_all_casrn():
    """
    Retrieve a list of substances in the database

    Returns:
        list: a list of unique casrn 
    """

    try:
        query = Substance().search().query("match", doctype=Doctype.SUBSTANCE)
        casrns = [substance.casrn for substance in query.scan()].sort()
        
    except Exception as e:
        print(e)

    return casrns


def casrn_search():
    return dbc.Row([
                dbc.Col(casrn_query(), className="col-4"),
                dbc.Col(substance_info_card, className="col-8")
            ], className="g-10")


def full_text_search():
    return html.Div([
        dbc.Row([
            dbc.Col(
                dbc.Input(id="search-text-input", type="text", placeholder="Enter the terms here", className="mb-2")
                , width=10), 
            dbc.Col(dbc.Button("Search", color="primary", id="search-button", className="w-100"), width=2)
        ], className="g-2"),
        du.multiselect_new_no_button("CASRN", "casrn-filter", options=[]),
        dcc.Loading([
            dcc.Store(id="loading-text-casrn-stats"),
            dbc.Row([
                dbc.Col(html.Div([
                    dbc.Col(dcc.Graph(figure=px.bar(), id="top-casrn-barchart")),
                    html.Span("Check substance info by clicking on a bar in the above chart")
                ]), width=4), 
                dbc.Col(substance_info_card, width=8) 
            ], className="g-3 mt-2")
        ], target_components={"loading-text-casrn-stats": "data"})
        
        
    ], className="m-3")


def search_bar() -> html.Div:
    return html.Div([
                dcc.Tabs([
                    dcc.Tab(label="CASRN", value="casrn"),
                    dcc.Tab(label="Full Text Search", value="text")
                ], id="search-method-tab", value="casrn"),
                html.Div(id="search-bar-content-div", className="py-2")
            ], id="search-bar-div", style={"minHeight": BAR_HEIGHT})


@callback(
    Output("search-bar-content-div", "children"),
    Input("search-method-tab", "value")
)
def update_search_method_tab(tab):
    if tab == "casrn":
        return html.Div(casrn_search())
    elif tab == "text":
        return full_text_search()


@callback(
    Output("search-button", "disabled"), 
    Input("search-text-input", "value")
)
def disable_button_if_no_text(text):
    return not text

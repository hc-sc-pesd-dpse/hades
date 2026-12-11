import dash_bootstrap_components as dbc
from dash import Input, Output, callback, html

from frontend.components.general import custom_components as du
from frontend.utils.casrn import clean_casrn, validate_casrn



def casrn_query() -> html.Div:
        
    title = du.heading("Query")


    cached_casrns = html.Datalist(
        id="cached-casrn-list", 
        children=[html.Option(value=x) for x in []] 
    )


    casrn_input = dbc.Row([
        dbc.Col([
            html.Label("CAS RN"),
            dbc.Input(
                id='casrn-input', 
                type='text', 
                list='cached-casrn-list',
                placeholder='Enter CAS RN with dashes', 
                className='mb-2'
            ), 
            
        ]), 
        html.Div(id='casrn-validation-status')
    ])

    synonym_input_by_name = du.multiselect_new( 
        label='Substance Names',
        id='synonym-input-name',
        options=[],
    )

    query_form = html.Div([
        title, 
        casrn_input, 
        cached_casrns # TODO: Switch cached_casrn to synonym_input_by_name
    ], className="m-3")

    return query_form
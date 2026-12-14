import dash_bootstrap_components as dbc
from dash import Input, Output, callback, html

from db.enums import Doctype
from db.models import Substance
from frontend.components.general import custom_components as du
from frontend.utils import casrn as casrn_preprocessing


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



@callback(
    Output('casrn-validation-status', 'children'), 
    Input('casrn-input', 'value')
)
def update_casrn_validation_status(casrn):
    cleaned = casrn_preprocessing.clean_casrn(casrn)

    if not cleaned: 
        return None

    if casrn_preprocessing.validate_casrn(cleaned):
        return dbc.Alert(
            [html.I(className='fa-solid fa-fw fa-check'), 'CAS RN is valid'], 
            color='success',
            className='mb-0 py-2'
        )
    else: 
        return dbc.Alert(
            [html.I(className='fa-solid fa-fw fa-exclamation'), 'CAS RN is invalid'], 
            color='danger',
            className='mb-0 py-2'
        )


@callback(
    Output('cached-casrn-list', 'children'),
    Input('casrn-input', 'value')
)
def update_casrn_cached_list(casrn):
    """
    Populate CAS RN autocomplete suggestions.

    Retrieves the first 20 matching CAS RNs whose values begin with the
    user-entered text.

    Args:
        casrn (str): User-entered CAS RN fragment.

    Returns:
        list[html.Option]: Autocomplete options.
    """

    clean_casrn = casrn_preprocessing.clean_casrn(casrn)
    if clean_casrn:
        search = (Substance().search()
                        .query("prefix", casrn=clean_casrn)
                        .query("match", doctype=Doctype.SUBSTANCE)
                        [:20]
                        )

        possible_casrns = [html.Option(value=data.casrn) for data in search]

        return possible_casrns
    else:
        return []


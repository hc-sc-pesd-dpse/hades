import dash_bootstrap_components as dbc
from dash import Input, Output, callback, html

from frontend.components.general import custom_components as du
from frontend.utils.casrn import clean_casrn, validate_casrn

SYNONYM_OPTIONS = ['MeSH', 'CompTox', 'IUPAC', 'GC Inventories']

title = du.heading("Query")


cached_casrns = html.Datalist(
    id="cached-casrn-list", 
    children=[html.Option(value=x) for x in []] # TODO: Get the CAS RN list from backend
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

synonym_input_by_source = du.multiselect_new(
    label='Substance Names',
    id='synonym-input-source',
    options=SYNONYM_OPTIONS,
    values=SYNONYM_OPTIONS,
    cb_value=True,
)

synonym_input_by_name = du.multiselect_new(
    label='Substance Names',
    id='synonym-input-name',
    options=[],
)

hazard_input = du.multiselect_new(
    label='Hazard Endpoints',
    id='hazard-input',
    options=[]
    #options=queries[queries['category']=='Hazard Endpoints']['subject'],
)

type_input = du.multiselect_new(
    label='Type of Study',
    id='type-input',
    options=[]
    #options=queries[queries['category']=='Type of Study']['subject'],
)

route_input = du.multiselect_new(
    label='Route of Administration',
    id='route-input',
    options=[]
    #options=queries[queries['category']=='Route of Administration']['subject'],
)

vp_input = du.multiselect_new(
    label='Disproportionately Affected Populations',
    id='vp-input',
    options=[]
    #options=queries[queries['category']=='Vulnerable Populations']['subject'],
)

submit_button = du.rowcol(
    dbc.Button('Sumbit', id='submit', color='info')
)


@callback(
    Output('casrn-validation-status', 'children'), 
    Input('casrn-input', 'value')
)
def update_casrn_validation_status(casrn):
    cleaned = clean_casrn(casrn)

    if not cleaned: 
        return None

    if validate_casrn(cleaned):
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



query_form = du.rowcol([
    title, 
    casrn_input, 
    submit_button
])
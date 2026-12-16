'''
Custom components using Bootstrap styling for Dash.
'''

import json

import dash_bootstrap_components as dbc
from dash import dcc, html


def rowcol(obj):
    return dbc.Row(dbc.Col(children=obj, className='mb-3'))

def inline_label(obj, label:str='X-Axis'):
    return dbc.Row([
        dbc.Col(html.Label(label, className='col-form-label'), width=3),
        dbc.Col(obj, width=9),
    ])

def header(title:str='Title', lead:str='Lead'):
    return dbc.Row(dbc.Col([
        html.H1(title, className='mt-3'),
        html.P(lead, className='lead'),
    ]))

def heading(text:str='Heading', id:str=''):
    return rowcol([html.Hr(), html.H3(text, id=id)])

def infocard(info:str='Info...'):
    return rowcol(
        dbc.Card(html.P([
            html.I(className='fas fa-fw fa-info-circle'),
            f' {info}',
            ], className='card-text'),
            className='text-light bg-info p-2',
        )
    )

def footer(text:str='Footer Text'):
    return html.Footer(
        html.P([
            html.I(className='fa-brands fa-canadian-maple-leaf'),
            f' {text}',
        ], className='col-md-4 mb-0 text-muted'),
        className='d-flex flex-wrap justify-content-between align-items-center py-3 my-4 border-top',
    )

def multiselect(label:str, id:str, options:list, values:list=None):  # noqa: RUF013
    return rowcol([
        html.Label(label),
        dcc.Dropdown(
            id=id,
            options=options,
            value=values,
            multi=True
        )
    ])

def multiselect_new(label:str, id:str, options:list, values:list=None, cb_value:bool=False, disabled:bool=False):  # noqa: RUF013
    cb = dbc.Checkbox(
        label='Select all',
        value=cb_value,
        id=f'{id}-cb',
        className='form-check-reverse',
        labelClassName='text-muted mb-0 ml-2',
    )
    return rowcol([
        dbc.Row([
            dbc.Col(html.Label(label), width=7),
            dbc.Col(cb, width=5, className='d-flex justify-content-end'),
        ]),
        dcc.Dropdown(
            id=id,
            options=options,
            value=values,
            multi=True,
            clearable=False,
            disabled=disabled,
        )
    ])

def multiselect_new_clear_button(label:str, id:str, options:list, values:list=None, cb_value:bool=False, disabled:bool=False):  # noqa: RUF013
    cb = dbc.Button( # clear button
        'Clear Filter',
        id=f'{id}-cb',
        color="secondary",
        className='mb-0 ml-2',
    )
    return rowcol([
        dbc.Row([
            dbc.Col(html.Label(label), width=7),
            dbc.Col(cb, width=5, className='d-flex justify-content-end'),
        ], className="mb-1"),
        dcc.Dropdown(
            id=id,
            options=options,
            value=values,
            multi=True,
            clearable=False,
            disabled=disabled,
        )
    ])

def description_list(d:dict):
    items = []
    for k, v in d.items():
        if isinstance(v, list):
            items.append(html.Dt(k, style={'margin-top': '0.5rem'}))
            items.extend([html.Dd(x, style={'margin-bottom': '0rem'}) for x in v])
        else:
            items.extend([html.Dt(k), html.Dd(v)])
    return html.Dl(items)

def table(data:dict | list[dict], bordered:bool=False, striped:bool=False):
    '''TO DO: add better handling of values, not just converting them to str.'''
    if data:
        if isinstance(data, list):
            table_header = html.Thead(html.Tr([html.Th(k) for k, v in data[0].items()]))
            rows = [html.Tr([html.Td(str(v)) for k, v in y.items()]) for y in data]
            table_body = html.Tbody(rows)
            return dbc.Table([table_header, table_body], bordered=True, striped=striped)
        elif isinstance(data, dict):
            rows = [html.Tr([html.Th(k), html.Td(str(v))]) for k, v in data.items()]
            table_body = html.Tbody(rows)
            return dbc.Table([table_body], className='table-sm', bordered=bordered, striped=striped)

def inline_list(data:list[str]):
    items = [html.Li(x, className='list-inline-item') for x in data]
    return html.Ul(items, className='list-inline')

def standard_list(data:list[str]):
    return html.Ul([html.Li(x) for x in data])

def external_link(href:str, text:str='Link', truncate:int=100):
    if isinstance(href, str):
        if len(text) > truncate:
            text = f'{text[:truncate-3]}...'
        return html.A([
                f'{text} ',
                html.I(className='fa-solid fa-up-right-from-square'),
            ],
            href=href,
            target='_blank'
        )

def pmid_url(pmid:str) -> str:
    if pmid:
        return f'https://pubmed.ncbi.nlm.nih.gov/{pmid}/'
    return ''

def doi_url(doi:str) -> str:
    if doi:
        return f'https://doi.org/{doi}'
    return ''

def pmc_url(pmcid:str) -> str:
    if pmcid:
        return f'https://www.ncbi.nlm.nih.gov/pmc/articles/{pmcid}/'

def pubtator_url(pmid:str) -> str:
    if pmid:
        return f'https://www.ncbi.nlm.nih.gov/research/pubtator/?view=publication&pmid={pmid}'
    return ''

def short_reference(d:dict) -> str:
    s = '{} et al., {}. {}, {}, {}.'
    s = s.format(d.get('first_author'), d.get('journal'), d.get('year'), d.get('volume'), d.get('pages'))
    return s

def json_markdown(d:dict):
    return dcc.Markdown(f'```json\n{json.dumps(d, indent=4)}\n```')

def article_meta(d:dict):
    n_keywords = len(d.get('keywords')) if d.get('keywords') else 0
    n_chemicals = len(d.get('chemicals')) if d.get('chemicals') else 0
    n_mesh = len(d.get('mesh')) if d.get('mesh') else 0
    return dbc.Accordion([
        dbc.AccordionItem(json_markdown(d.get('keywords')), title=f'Keywords ({n_keywords})'),
        dbc.AccordionItem(json_markdown(d.get('chemicals')), title=f'Chemicals ({n_chemicals})'),
        dbc.AccordionItem(json_markdown(d.get('mesh')), title=f'MeSH ({n_mesh})'),
    ])

def article(d:dict):
    if rs := d.get('relevance_score'):
        rs = f'{rs:0.4f}'
    else:
        rs = 'None'
    return html.Div([
        html.H3(d.get('title')),
        html.P(short_reference(d), className='text-muted'),
        dbc.Row([
            dbc.Col(f"Relevance Score: {rs}", width=4),
            dbc.Col(
                html.P(['PMID: ', html.A(d.get('pmid'), href=pmid_url(d.get('pmid')), target='_blank')]),
                width=4
            ),
            dbc.Col(
                html.P(['PMCID: ', html.A(d.get('pmcid'), href=pmc_url(d.get('pmcid')), target='_blank')]),
                width=4
            ),
            dbc.Col(
                html.P(['MeSH Annotation: ', html.A(d.get('pmid'), href=pubtator_url(d.get('pmid')), target='_blank')]),
                width=4
            ),
            dbc.Col(
                html.P(['DOI: ', html.A(d.get('doi'), href=doi_url(d.get('doi')), target='_blank')]),
                width=4
            ),
        ]),
        dcc.Markdown(d.get('markdown')),
        html.H4('Subjects'),
        html.P(d.get('subjects')),
        html.H4('PubMed Data'),
        article_meta(d),
    ])

def article_modal(d:dict):
    return dbc.Modal([
        dbc.ModalHeader(dbc.ModalTitle('Article')),
        dbc.ModalBody(article(d)),
    ], is_open=True, id='abstract-modal', size='xl')

def info_alert(text:str):
    return rowcol(
        dbc.Alert(html.Div([
                html.Div(
                    html.I(className='fa-solid fa-fw fa-2x fa-triangle-exclamation'),
                    className='p-2 pe-4',
                ),
                html.Div(text),
            ],
            className='d-flex flex-row',
        ),
        dismissable=True,
        class_name='mt-4 mb-0',
        color='info'
    ))

def status_alert(text, is_success: bool=True):
    icon = "fa-check" if is_success else "fa-circle-exclamation"
    color = "success" if is_success else "danger"
    return dbc.Alert(html.Div([
                html.Div(
                    html.I(className=f"fa-solid fa-fw {icon}")
                , className='p-2'),
                html.Div(text)
            ], className="d-flex flex-row align-items-center"
        ),
        dismissable=False,
        className="mb-4",
        color=color
    )
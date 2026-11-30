import dash_bootstrap_components as dbc
from dash import dcc, html

import frontend.components.general.custom_components as du


def identifiers_row(document_ids) -> dbc.Row:

    row_content = []
    for id in document_ids:
        if id.identifier_type == "doi":
            link = f"https://doi.org/{id.identifier}"
        else: 
            link = f"https://pubmed.ncbi.nlm.nih.gov/{id.identifier}" 

        row_content.append(dbc.Col(
            html.Div(children=[
                html.Span(f"{id.identifier_type.upper()}:"),
                html.A(id.identifier, href=link, target="_blank")
            ], className="gap-1 d-flex")
            
        ))

    return row_content

def get_reference(document):

    s = '{} {}. {} {} {}.'
    first_author = document.first_author
    return s.format(
        f'{first_author} et al.' if first_author else '',
        f'{document.journal},' if document.journal else '', 
        f'{document.year},' if document.year else '', 
        f'{document.volume},' if document.volume else '', 
        f'{document.pages}' if document.pages else ''
    )


def layout(document, document_ids) -> html.Div:

    document_metadata = []
    info_row_content = identifiers_row(document_ids)
    
    info_row_content += [
        dbc.Col(html.P(f"{item.get("type")}: {item.get("value")}"), className="col-4")
        for item in document_metadata
    ]

    return html.Div([
        html.P(get_reference(document), className="text-muted"), 
        dbc.Row(info_row_content), 
        html.Div(children=[
            du.heading("Title and Abstract"),
            html.Div(id="document-abstract", children=[
                html.P(document.abstract)
            ])
        ])
        
    ])


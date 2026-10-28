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
                html.Span(f"{id.identifier_type}:"),
                html.A(id.identifier, href=link, target="_blank")
            ], className="gap-1 d-flex")
            
        ))

    return row_content


def layout(document, document_ids) -> html.Div:

    document_metadata = []
    if document.created:
        document_metadata.append({"type": "Created", "value": document.created.date()})

    if document.modified:
        document_metadata.append({"type": "Modified", "value": document.modified.date()})

    info_row_content = identifiers_row(document_ids)
    
    info_row_content += [
        dbc.Col(html.P(f"{item.get("type")}: {item.get("value")}"), className="col-4")
        for item in document_metadata
    ]

    return html.Div([
        html.P(document.reference, className="text-muted"), 
        dbc.Row(info_row_content), 
        html.Div(children=[
            du.heading("Abstract"),
            dcc.Loading(children=html.Div(id="document-abstract"), type="graph")
        ])
        
    ])


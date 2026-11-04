import dash
import dash_bootstrap_components as dbc
import pandas as pd
from dash import Input, Output, State, callback, dcc, html

from db import queries
from db.models import Article, ArticleIdentifier
from frontend.app_settings import BASE_URL
from frontend.components import data_table, query_form, substance_summary
from frontend.components.general.custom_components import heading
from frontend.pages.home_page import substance_info_card
from frontend.utils import image
from tqdm import tqdm

COLUMNS = ["id", 'relevance', 'PMID', 'DOI', 'Year', 'Journal', 'Abstract']


def get_related_documents(casrn: str):
    article_search = queries.ArticleSearch()
    print(article_search)
    try:
        documents = list(
            article_search.search()
            .query("match", casrn=casrn).scan())
        print("documents", len(documents))
    except Exception as e: 
        print(e)
        return

    ids = [document.meta.id for document in documents]
    print("ids", len(ids))

    document_ids_results = list(
        queries.ArticleIdentifierSearch().search()
        .query("terms", article_id=ids).scan())

    documents_ids = {}
    for id in document_ids_results:
        document = documents_ids.get(id.article_id, [])
        document.append(id)

        documents_ids[id.article_id] = document 

    related_documents = []

    for document in documents:
        ids = documents_ids.get(document.meta.id, [])

        related_documents.append(
            {
                "id": document.meta.id, 
                "title": f"[{document.title}]({BASE_URL}document/{document.meta.id})", 
                "journal": document.journal, 
                "year": document.year, 
                "identifiers": get_external_links(ids)
            }
        )
    return pd.DataFrame(related_documents)


dash.register_page(
    __name__, 
    path="/"
)

            
def get_external_links(identifiers: list[ArticleIdentifier]):
    buttons = []
    for id in identifiers:
        if id.identifier_type == "doi":
            buttons.append(
                f"[DOI](https://doi.org/{id.identifier})"
            )
        elif id.identifier_type == "pmid":
            buttons.append(
                f"[PMID](https://pubmed.ncbi.nlm.nih.gov/{id.identifier})"
            )
    return "\n".join(buttons)


def article_table():
    header = heading("Related Articles")
    table_div = dcc.Loading(
        children=html.Div(id="document-table-div", style={"minHeight": "200px"}), 
        type="graph", 
    )
    return html.Div([header, table_div])
    


def layout():
    return html.Div([
        dbc.Row([
            dbc.Col(query_form, className="col-4"), 
            dbc.Col(substance_info_card, className="col-8")
        ], className="g-10"),
        substance_summary,
        article_table(), 
    ])


@callback(
    Output('substance-image', 'src', allow_duplicate=True),
    Output('substance-image-menu', 'options'),
    Output('substance-image-menu', 'value'),
    Output('document-table-div', 'children'),
    Input('casrn-input', 'value'),
    prevent_initial_call=True
)
def update_substance_info(casrn: str):
    print("Casrn", casrn)
    
    options = image.get_image_options(casrn)
    if options:
        image_path = image.get_image_path(casrn, options[0])
        value = options[0]
        print("image_path", image.get_image_path(casrn, options[0]))
        print("actual graph", dash.get_asset_url(image_path))

        data = get_related_documents(casrn)

        columns = ["id", "title", "year", "journal", "identifiers"]
        doc_table = data_table(data, columns, presentation={"title": "markdown", "identifiers": "markdown"}, id="document-table", sort_column_id="id")

        return dash.get_asset_url(image_path), options, value, doc_table

    return None, [], None, None

@callback(
    Output('substance-image', 'src', allow_duplicate=True),
    State('casrn-input', 'value'),
    Input('substance-image-menu', 'value'),
    prevent_initial_call=True
)
def update_substance_image(casrn: str, option: str):
    image_path = image.get_image_path(casrn, option)
    return dash.get_asset_url(image_path)


import dash
import dash_bootstrap_components as dbc
import pandas as pd
from dash import Input, Output, State, callback, dcc, html
from tqdm import tqdm

from db import queries
from db.enums import Doctype
from db.models import ArticleIdentifier, Substance
from db.queries import get_most_common
import plotly.express as px
from frontend.app_settings import BASE_URL
from frontend.components import data_table, query_form, substance_summary
from frontend.components.general.custom_components import (
    description_list,
    heading,
    standard_list,
)
from frontend.pages.home_page import substance_info_card
from frontend.utils import image, casrn as casrn_preprocessing

COLUMNS = ["id", 'relevance', 'PMID', 'DOI', 'Year', 'Journal', 'Abstract']


def get_related_documents(casrn: str):
    year_counts = {}
    try:
        query = queries.ArticleSearch().search().query("match", casrn=casrn)
        documents = list(query.scan())
        print("documents", len(documents))

        year_counts = get_most_common(query, "year", order={"_key": "asc"})
    except Exception as e: 
        print(e)
        return

    ids = [document.meta.id for document in documents]

    document_ids_results = list(
        queries.ArticleIdentifierSearch().search()
        .query("terms", article_id=ids).scan())

    documents_ids = {}
    for document_id in document_ids_results:
        document = documents_ids.get(document_id.article_id, [])
        document.append(document_id)

        documents_ids[document_id.article_id] = document 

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
    return pd.DataFrame(related_documents), year_counts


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
    Output('cached-casrn-list', 'children'), 
    Input('casrn-input', 'value')
)
def update_casrn_cached_list(casrn):

    clean_casrn = casrn_preprocessing.clean_casrn(casrn)
    search = (Substance().search()
                       .query("prefix", casrn=clean_casrn)
                       .query("match", doctype=Doctype.SUBSTANCE)
                       .scan()
                       .sort("casrn")
                       )

    possible_casrns = [html.Option(value=data.casrn) for data in search]

    return possible_casrns
    
    

@callback(
    Output('substance-image', 'src', allow_duplicate=True),
    Output('substance-image-menu', 'options'),
    Output('substance-image-menu', 'value'),
    Input('casrn-input', 'value'),
    prevent_initial_call=True
)
def update_substance_image_options(casrn: str):
    if casrn:

        # Get image options 
        options = image.get_image_options(casrn)
        if options:
            image_path = image.get_image_path(casrn, options[0])
            value = options[0]
            print("image_path", image.get_image_path(casrn, options[0]))
            print("actual graph", dash.get_asset_url(image_path))

            return dash.get_asset_url(image_path), options, value

    return None, [], None


@callback(
    Output('document-table-div', 'children'), 
    Output('year-histogram', 'figure'),
    Input('casrn-input', 'value')
)
def update_related_article_table(casrn: str):
    if casrn:
        data, year_counts = get_related_documents(casrn)

        columns = ["title", "year", "journal", "identifiers"]
        doc_table = data_table(data, columns, presentation={"title": "markdown", "identifiers": "markdown"}, id="document-table", sort_column_id="title")

        
        if len(data) == 0:
            return html.Span("No related article"), px.histogram(pd.DataFrame([]))

        df = pd.DataFrame(year_counts.items(), columns=['Year', 'Count'])
        histogram = px.histogram(df, "Year", "Count")
        
        return doc_table, histogram


@callback(
    Output('names-accordion', 'children'), 
    Output('names-accordion', 'title'), 
    Output('general-info-accordion', 'children'),
    Output('substance-info-accordion', 'active_item'),
    Input('casrn-input', 'value')
)
def update_substance_info(casrn: str):
    if casrn:

        s = (Substance.search()
            .query('match', doctype=Doctype.SUBSTANCE)
            .query('match', casrn=casrn))

        substance = s.execute()[0]

        if substance:

            general_info = description_list({
                "created": substance.created.date(),
            })

            names = substance.name.split(", ")

            return standard_list(names), f"Names ({len(names)})", general_info, 'names-accordion'

    return html.Span("Select a substance to start"), "Names", html.Span("Select a substance to start"), None
        

@callback(
    Output('substance-image', 'src', allow_duplicate=True),
    State('casrn-input', 'value'),
    Input('substance-image-menu', 'value'),
    prevent_initial_call=True
)
def update_substance_image(casrn: str, option: str):
    if casrn:
        image_path = image.get_image_path(casrn, option)
        return dash.get_asset_url(image_path)

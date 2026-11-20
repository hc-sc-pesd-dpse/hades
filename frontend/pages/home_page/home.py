from urllib.error import HTTPError

import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import requests
from dash import Input, Output, State, callback, dcc, html

from common import config
from db import queries
from db.enums import Doctype, NERLabels, SpanTypes
from db.models import ArticleIdentifier, Substance
from db.queries import (
    get_most_common,
    get_normalized_text_counts,
    get_spans_and_entity_counts,
)
from frontend.app_settings import BASE_URL
from frontend.components import data_table, query_form, substance_summary
from frontend.components.data_table import get_column_mapping
from frontend.components.general.custom_components import (
    description_list,
    heading,
    standard_list,
)
from frontend.pages.home_page import substance_info_card
from frontend.utils import casrn as casrn_preprocessing
from frontend.utils import image

SORT_MODEL = [
    {"colId": "title", "sort": "asc", 'sortIndex': 1}, 
    {"colId": "year", "sort": "desc", 'sortIndex': 0}
]

TABLE_COLUMNS = [
    {
        "field": "title",
        "headerName": "Title",
        "type": "text",
        "cellRenderer": "markdown",
        "flex": 4, 
        "wrapText": True, 
        "autoHeight": True, 
    },
    {
        "field": "year",
        "headerName": "Year",
        "type": "numeric",
        'filter': 'agNumberColumnFilter',
        'filterParams': {
            'buttons': ["apply", "clear"], 
            'filterOptions': ['equals', 'greaterThanOrEqual', 'lessThanOrEqual', 'inRange', 'blank']
        },
        "flex": 1
    },
    {
        "field": "journal",
        "headerName": "Journal",
        "type": "text",
        "flex": 2
    },
    {
        "field": "identifiers",
        "headerName": "Identifiers",
        "type": "text",
        "cellRenderer": "markdown",
        "flex": 1, 
        'filter': False, 
        'sortable': False
    },
]

PAGE_SIZE = 20


def get_related_documents(casrn: str):
    try:
        query = queries.ArticleSearch().search().query("match", casrn=casrn)
        documents = list(query.scan())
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
                "title": f"[{document.title.title()}]({BASE_URL}document/{document.meta.id})", 
                "journal": document.journal, 
                "year": document.year, 
                "identifiers": get_external_links(ids)
            }
        )
    return pd.DataFrame(related_documents)

def get_related_documents_year_count(casrn: str):
    year_counts = {}
    try:
        query = queries.ArticleSearch().search().query("match", casrn=casrn)
        year_counts = get_most_common(query, "year", order={"_key": "asc"})
    except Exception as e:
        print(e)

    return year_counts
    


# App components 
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
    
    data = pd.DataFrame([])
    
    table_div = dcc.Loading(
        children=[
            dcc.Store(id="loading-table-data"),
            html.Div(id="document-table-div", style={"minHeight": "200px"}, children=[
            html.Span(id="document-table-message-span"),
            data_table(data, column_mapping=TABLE_COLUMNS, id="document-table", sort_model=SORT_MODEL)
        ])], 
        type="graph", 
        target_components={"loading-table-data": "data", 'document-table': 'rowData'})
    return html.Div([header, table_div])
    


def layout():
    return html.Div([
        dcc.Store('related-articles'),
        dcc.Store('article-year-counts'),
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
    
    

@callback(
    Output('substance-image', 'src', allow_duplicate=True),
    Output('substance-image-menu', 'options', allow_duplicate=True),
    Output('substance-image-menu', 'value', allow_duplicate=True),
    Input('casrn-input', 'value'),
    prevent_initial_call=True
)
def update_substance_image_options(casrn: str):
    casrn = casrn_preprocessing.clean_casrn(casrn)
    if casrn and casrn_preprocessing.validate_casrn(casrn):
        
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
    Output('related-articles', 'data'), 
    Output('article-year-counts', 'data'), 
    Output('loading-table-data', 'data'),
    Output('loading-ner', 'data'),
    Output('loading-year', 'data'),
    Output('loading-species', 'data'),
    Output('loading-adverse_effect', 'data'),
    Output('loading-endpoint', 'data'),
    Input('casrn-input', 'value'), 
    prevent_initial_call=True
)
def request_and_store_related_articles(casrn: str):
    casrn = casrn_preprocessing.clean_casrn(casrn)
    if casrn and casrn_preprocessing.validate_casrn(casrn):

        related_articles = get_related_documents(casrn)
        year_counts = get_related_documents_year_count(casrn)

        return related_articles.to_dict("records"), year_counts, True, True, True, True, True, True
    
    return None, None, True, True, True, True, True, True


@callback(
    Output('document-table', 'rowData'), 
    Output('document-table', 'columnState'),
    Input('related-articles', 'data'), 
    prevent_initial_call=True
)
def update_document_table_data(data):
    if not data: 
        return [], SORT_MODEL
    
    if len(data) == 0:
        return [], SORT_MODEL
    
    return data, SORT_MODEL


@callback(    
    Output('year-histogram', 'figure'),
    Output('ner-histogram', 'figure'),
    Output('species-barchart', 'figure'),
    Output('adverse_effect-barchart', 'figure'),
    Output('endpoint-barchart', 'figure'),
    Input('related-articles', 'data'), 
    Input('article-year-counts', 'data'),
)
def update_related_article_table(data, year_counts):
    if not data:
        return None, None, None, None, None

    if len(data) == 0: # No data
        return None, None, None, None, None

    data = pd.DataFrame(data)
    doc_ids = data["id"].tolist()
    species_count = get_normalized_text_counts(doc_ids, SpanTypes.NAMED_ENTITY, NERLabels.SPECIES)
    adverse_effect_count = get_normalized_text_counts(doc_ids, SpanTypes.NAMED_ENTITY, NERLabels.ADVERSE_EFFECT)
    endpoint_count = get_normalized_text_counts(doc_ids, SpanTypes.NAMED_ENTITY, NERLabels.ENDPOINT)

    # NER histogram 
    
    df = pd.DataFrame(get_spans_and_entity_counts(SpanTypes.NAMED_ENTITY, doc_ids), columns=['Label', "Count"])
    ner_histogram = px.histogram(df, "Label", "Count")

    # Year histogram
    df = pd.DataFrame(year_counts.items(), columns=['Year', 'Count'])
    year_histogram = px.histogram(df, "Year", "Count")

    # Species bar chart
    df = pd.DataFrame(species_count, columns=['Species', 'Count'])
    species_barchart = px.bar(df, "Species", "Count")

    # Adverse effect bar chart
    df = pd.DataFrame(adverse_effect_count, columns=['Adverse effect', 'Count'])
    adverse_effect_barchart = px.bar(df, "Adverse effect", "Count")

    # Species bar chart
    df = pd.DataFrame(endpoint_count, columns=['Endpoint', 'Count'])
    endpoint_barchart = px.bar(df, "Endpoint", "Count")


    
    return year_histogram, ner_histogram, species_barchart, adverse_effect_barchart, endpoint_barchart






@callback(
    Output("document-table-message-span", 'children'),
    Input("document-table", "rowData"),
    Input("document-table", "filterModel"), 
    Input("document-table", "paginationInfo"),
    Input("document-table", "virtualRowData"), 
    State("document-table", "paginationInfo")
)
def update_table_message(raw_documents_list, filterModel, pagination_info, filtered_data, pagination):

    count = len(raw_documents_list)

    if count == 0:
        return "Showing 0 to 0 of 0 articles"

    page_current = pagination_info["currentPage"]
    page_size = pagination["pageSize"]
    lower = page_current * page_size + 1
    upper = (page_current + 1) * page_size

    if filterModel:
        filtered_count = len(filtered_data)
        if filtered_count == 0:
            return f"Showing 0 to 0 of 0 articles (filtered from {count} articles)"
        return f"Showing {lower} to {min(upper, filtered_count)} of {filtered_count} articles (filtered from {count} articles)"
    else:
        return f"Showing {lower} to {min(upper, count)} of {count} articles"


def get_substance_synonyms(casrn: str) -> list[str]:
    url = f"{config.CMP_INVENTORY_URL}substance/{casrn}/synonyms"

    res = requests.get(url)
    if res.status_code == 200:
        data = res.json()
        return data["results"] 
    else:
        raise HTTPError(response=res)


@callback(
    Output('names-accordion', 'children'), 
    Output('names-accordion', 'title'), 
    Output('general-info-accordion', 'children'),
    Output('substance-info-accordion', 'active_item'),
    Input('casrn-input', 'value')
)
def update_substance_info(casrn: str):
    casrn = casrn_preprocessing.clean_casrn(casrn)
    if casrn and casrn_preprocessing.validate_casrn(casrn):

        s = (Substance.search()
            .query('match', doctype=Doctype.SUBSTANCE)
            .query('match', casrn=casrn))

        substance = s.execute()[0]

        if substance:

            general_info = description_list({
                "created": substance.created.date(),
            })

            names = [substance.name] # Can be replaced by a list of substance names

            return standard_list(names), f"Names ({len(names)})", general_info, 'names-accordion'

    return html.Span("Select a substance to start"), "Names", html.Span("Select a substance to start"), 'names-accordion'
        

@callback(
    Output('substance-image', 'src', allow_duplicate=True),
    State('casrn-input', 'value'),
    Input('substance-image-menu', 'value'),
    prevent_initial_call=True
)
def update_substance_image(casrn: str, option: str):
    casrn = casrn_preprocessing.clean_casrn(casrn)
    if casrn and casrn_preprocessing.validate_casrn(casrn):
        image_path = image.get_image_path(casrn, option)
        return dash.get_asset_url(image_path)

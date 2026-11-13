import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Input, Output, State, callback, dcc, html

from db import queries
from db.enums import Doctype, SpanTypes
from db.models import ArticleIdentifier, Substance
from db.queries import get_most_common, get_spans_and_entity_counts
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

TABLE_COLUMNS = [
    {
        "field": "title",
        "headerName": "Title",
        "type": "text",
        "cellRenderer": "markdown",
        "flex": 4, 
        "wrapText": True, 
        "autoHeight": True
    },
    {
        "field": "year",
        "headerName": "Year",
        "type": "numeric",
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
        "flex": 1
    },
]

PAGE_SIZE = 20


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
        children=html.Div(id="document-table-div", style={"minHeight": "200px"}, children=[
            html.Span(id="document-table-message-span"),
            data_table(data, page_size=PAGE_SIZE, column_mapping=TABLE_COLUMNS, id="document-table", sort_column_id="year")
        ]), 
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
    Output('document-table', 'rowData'), 
    Output('year-histogram', 'figure'),
    Output('ner-histogram', 'figure'),
    Input('casrn-input', 'value')
)
def update_related_article_table(casrn: str):
    casrn = casrn_preprocessing.clean_casrn(casrn)
    if casrn and casrn_preprocessing.validate_casrn(casrn):

        data, year_counts = get_related_documents(casrn)
        table_data = data.to_dict("records")

        if len(table_data) == 0:
            return table_data, None, None

        # NER histogram 
        doc_ids = data["id"].tolist()
        df = pd.DataFrame(get_spans_and_entity_counts(SpanTypes.NAMED_ENTITY, doc_ids), columns=['Label', "Count"])
        ner_histogram = px.histogram(df, "Label", "Count")

        # Year histogram
        df = pd.DataFrame(year_counts.items(), columns=['Year', 'Count'])
        year_histogram = px.histogram(df, "Year", "Count")
        
        return table_data, year_histogram, ner_histogram

    return [], None, None


@callback(
    Output("document-table-message-span", 'children'),
    Input("document-table", "rowData"),
    Input("document-table", "filterModel"), 
    Input("document-table", "paginationInfo"),
    Input("document-table", "virtualRowData")
)
def update_table_message(raw_documents_list, filterModel, pagination_info, filtered_data):

    count = len(raw_documents_list)

    if count == 0:
        return "Showing 0 to 0 of 0 articles"

    page_current = pagination_info["currentPage"]
    lower = page_current * PAGE_SIZE + 1
    upper = page_current * PAGE_SIZE + PAGE_SIZE

    if filterModel:
        filtered_count = len(filtered_data)
        if filtered_count == 0:
            return f"Showing 0 to 0 of 0 articles (filtered from {count} articles)"
        return f"Showing {lower} to {min(upper, filtered_count)} of {filtered_count} articles (filtered from {count} articles)"
    else:
        return f"Showing {lower} to {min(upper, count)} of {count} articles"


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

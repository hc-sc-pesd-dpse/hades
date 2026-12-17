import json
import math
import time
from datetime import datetime, timezone
from itertools import combinations
from urllib.error import HTTPError

import dash
import dash_bootstrap_components as dbc
import dash_cytoscape as cyto
import pandas as pd
import plotly.express as px
import requests
from dash import Input, Output, Patch, State, callback, dcc, html
from elasticsearch.dsl import Search
from tqdm import tqdm

from common import config
from db import queries
from db.enums import Doctype, NERLabels, SpanTypes
from db.models import Article, ArticleIdentifier, Sentence, Span, Substance
from db.queries import (
    get_most_common,
    get_normalized_text_counts,
    get_spans_and_entity_counts,
    get_unique_items,
)
from frontend.app_settings import BASE_URL
from frontend.components.general.custom_components import (
    standard_list,
    status_alert,
)
from frontend.pages.home_page import (
    SORT_MODEL,
    article_table,
    search_bar,
    substance_summary,
)
from frontend.utils import casrn as casrn_preprocessing
from frontend.utils import image
from pipeline.implementation import ExcelOutput


def get_related_documents(query: Search[Article]):
    """
    Retrieve articles associated with a CAS RN and prepare them for display.

    Queries Elasticsearch for articles matching the specified CAS RN, loads
    associated article identifiers, and returns both a table-friendly dataset
    and a detailed dictionary of article records for export operations.

    Args:
        search_str (str): string to be search (casrn/full text search)
        is_casrn (bool): indicator of the search_str is a casrn

    Returns:
        tuple[list[dict], dict]:
            - List of article records formatted for display in the AG Grid.
            - Dictionary mapping article IDs to complete article data.
    """


    try:
        documents = list(query.scan())
    except Exception as e:
        print(e)
        return

    ids = [document.meta.id for document in documents]

    document_ids_results = list(
        ArticleIdentifier().search()
        .query("terms", article_id=ids)
        .query("match", doctype="article_identifier").scan())

    documents_ids = {}
    for document_id in document_ids_results:
        document = documents_ids.get(document_id.article_id, [])
        document.append(document_id)

        documents_ids[document_id.article_id] = document

    display_documents = []
    full_detail_documents = {}

    for document in documents:
        ids = documents_ids.get(document.meta.id, [])

        try:
            display_documents.append(
                {
                    "id": document.meta.id,
                    "title": f"[{document.title.title()}]({BASE_URL}document/{document.meta.id})",
                    "journal": document.journal,
                    "year": int(document.year) if document.year else 0,
                    "identifiers": get_external_links(ids),

                }
            )
        except TypeError as te:
            print(te)
            print(document.year)
            print("Failed at get_related_documents")
            raise TypeError()
        except Exception as e:
            print(e)
            print("Failed 1")
            raise Exception

        full_detail_documents[document.meta.id] = document.to_dict()

    return display_documents, full_detail_documents




# App components
dash.register_page(
    __name__,
    path="/"
)


def get_external_links(identifiers: list[ArticleIdentifier]):
    """
    Convert article identifiers into markdown links.

    Supports DOI and PMID identifiers.

    Args:
        identifiers (list[ArticleIdentifier]): Identifiers associated with
            an article.

    Returns:
        str: Markdown-formatted links separated by newlines.
    """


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





def layout():
    return html.Div([
        dcc.Store('related-articles'),
        dcc.Store('related-articles-casrns'),
        dcc.Store('full-detail-articles'),
        dcc.Store('article-year-counts'),
        dcc.Store('article-casrn-counts'),
        dcc.Store('articles-spans-entities'),
        search_bar(),
        substance_summary(),
        article_table(),
    ])



@callback(
    Output('substance-image', 'src', allow_duplicate=True),
    Output('substance-image-menu', 'options', allow_duplicate=True),
    Output('substance-image-menu', 'value', allow_duplicate=True),
    Input('casrn-input', 'value'),
    prevent_initial_call=True
)
def update_substance_image_options_by_casrn_input(casrn):
    return update_substance_image_options(casrn)


@callback(
    Output('substance-image', 'src', allow_duplicate=True),
    Output('substance-image-menu', 'options', allow_duplicate=True),
    Output('substance-image-menu', 'value', allow_duplicate=True),
    Input("top-casrn-barchart", "clickData"),
    prevent_initial_call=True
)
def update_substance_image_options_by_click_text_search_casrn_bar(clicked_bar):
    if clicked_bar: 
        casrn = clicked_bar["points"][0].get("x")

        return update_substance_image_options(casrn)

    else:
        return update_substance_image_options("")



def update_substance_image_options(casrn: str):
    casrn = casrn_preprocessing.clean_casrn(casrn)
    if casrn and casrn_preprocessing.validate_casrn(casrn):

        # Get image options
        options = image.get_image_options(casrn)
        if options:
            image_path = image.get_image_path(casrn, options[0])
            value = options[0]
            print("image_path", image_path)

            return image_path, options, value

    return None, [], None


@callback(
    Output('related-articles', 'data', allow_duplicate=True),
    Output('full-detail-articles', 'data', allow_duplicate=True),
    Output('article-year-counts', 'data', allow_duplicate=True),
    Output('status-alert-div', 'children', allow_duplicate=True),
    Output('loading-table-data', 'data', allow_duplicate=True),
    Output('loading-ner', 'data', allow_duplicate=True),
    Output('loading-year', 'data', allow_duplicate=True),
    Output('loading-span-text', 'data', allow_duplicate=True),
    Output('loading-cytoscape', 'data', allow_duplicate=True),
    Input('casrn-input', 'value'),
    prevent_initial_call=True
)
def request_and_store_related_articles_by_casrn(casrn: str):
    """
    Load and cache article data for a substance.

    Retrieves article records, publication year statistics, and status
    information for the provided CAS RN and stores them in client-side
    Dash stores for subsequent callbacks.

    Args:
        casrn (str): CAS Registry Number entered by the user.

    Returns:
        tuple: Cached article data, status alert, and loading state updates.
    """
     
    casrn = casrn_preprocessing.clean_casrn(casrn)
    if casrn and casrn_preprocessing.validate_casrn(casrn):
        print(casrn)

        start = time.time()
        utc_start = datetime.now(timezone.utc)
        utc_start = utc_start.strftime("%Y-%m-%d at %H:%M:%S UTC")

        query = Article().search().query("match", casrn=casrn).query("match", doctype=Doctype.ARTICLE)

        try:
            display_articles, full_detail_articles = get_related_documents(query)
            year_counts = get_most_common(query, "year", order={"_key": "asc"})
        except Exception as e:
            return (None, None, None,
                    status_alert("Failed to fetch articles: " + str(e), False),
            True, True, True, True, True)

        end = time.time()
        runtime = end - start
        status_text = f"{len(display_articles)} articles found in {runtime:.3f} seconds on {utc_start}"

        print(len(display_articles))
        return (display_articles,
                full_detail_articles,
                year_counts,
                status_alert(status_text, True),
                True, True, True, True, True)

    return (None, None, None, None,
            True, True, True, True, True)


@callback(
    Output('related-articles', 'data', allow_duplicate=True),
    Output('full-detail-articles', 'data', allow_duplicate=True),
    Output('article-year-counts', 'data', allow_duplicate=True),
    Output('article-casrn-counts', 'data'),
    Output('related-articles-casrns', 'data'),
    Output('status-alert-div', 'children', allow_duplicate=True),
    Output('loading-table-data', 'data', allow_duplicate=True),
    Output('loading-ner', 'data', allow_duplicate=True),
    Output('loading-year', 'data', allow_duplicate=True),
    Output('loading-span-text', 'data', allow_duplicate=True),
    Output('loading-cytoscape', 'data', allow_duplicate=True),
    Output('loading-text-casrn-stats', 'data', allow_duplicate=True),
    State('search-text-input', 'value'),
    Input('search-button', 'n_clicks'),
    prevent_initial_call=True
)
def request_and_store_related_articles_by_text_search(text: str, n_clicks):
    """
    Retrieve and cache articles matching a full-text search query.

    Searches article titles and abstracts using the provided text, then
    retrieves matching articles, publication year counts, CASRN counts,
    and unique CASRNs. Stores the results in client-side Dash stores
    for use by subsequent callbacks.

    Args:
        text (str): Search text entered by the user.
        n_clicks (int): Number of times the search button has been clicked.

    Returns:
        tuple: A tuple containing:
            - display_articles: Article data formatted for display.
            - full_detail_articles: Complete article records.
            - year_counts: Article counts grouped by publication year.
            - top_casrns: Most common CASRNs and their counts.
            - related_casrns: Unique CASRNs associated with matching articles.
            - status_alert: Search status message or error notification.
            - loading_states: Five flags indicating that dependent
            components should update.

        Returns None for the retrieved data if an exception occurs.
    """
    if text:

        start = time.time()
        utc_start = datetime.now(timezone.utc)
        utc_start = utc_start.strftime("%Y-%m-%d at %H:%M:%S UTC")

        query = Article().search().query("query_string", query=text, fields=["abstract", "title"], default_operator="AND").query("match", doctype=Doctype.ARTICLE)


        try:
            display_articles, full_detail_articles = get_related_documents(query)
            year_counts = get_most_common(query, "year", order={"_key": "asc"})
            related_casrns = get_unique_items(query, "casrn", limit=200)
            top_casrns = get_most_common(query, "casrn")
        except Exception as e:
            return (None, None, None, None, None,
                    status_alert("Failed to fetch articles: " + str(e), False),
            True, True, True, True, True, True)

        end = time.time()
        runtime = end - start
        status_text = f"{len(display_articles)} articles found in {runtime:.3f} seconds on {utc_start}"

        print(len(display_articles))
        return (display_articles,
                full_detail_articles,
                year_counts,
                top_casrns,
                related_casrns,
                status_alert(status_text, True),
                True, True, True, True, True, True)

    return (None, None, None, None,
                True, True, True, True, True, True, True, True)


@callback(
    Output('related-articles', 'data', allow_duplicate=True),
    Output('full-detail-articles', 'data', allow_duplicate=True),
    Output('article-year-counts', 'data', allow_duplicate=True),
    Output('status-alert-div', 'children', allow_duplicate=True),
    Output('loading-table-data', 'data', allow_duplicate=True),
    Output('loading-ner', 'data', allow_duplicate=True),
    Output('loading-year', 'data', allow_duplicate=True),
    Output('loading-span-text', 'data', allow_duplicate=True),
    Output('loading-cytoscape', 'data', allow_duplicate=True),
    State('search-text-input', 'value'),
    Input('casrn-filter', 'value'),
    prevent_initial_call=True
)
def request_and_store_related_articles_by_text_search_casrn_filter(text: str, casrn_filter):
    """
    Retrieve and cache text search results filtered by CASRN.

    Searches article titles and abstracts using the provided text,
    optionally restricting results to the selected CASRNs. Retrieves
    matching articles and publication year counts, then updates
    client-side Dash stores for use by subsequent callbacks.

    Args:
        text (str): Search text entered by the user.
        casrn_filter (list[str]): CASRNs used to filter matching articles.
            If empty or None, no CASRN filter is applied.

    Returns:
        tuple: A tuple containing:
            - display_articles: Article data formatted for display.
            - full_detail_articles: Complete article records.
            - year_counts: Article counts grouped by publication year.
            - status_alert: Search status message or error notification.
            - loading_states: Five flags indicating that dependent
            components should update.

        Returns None for the retrieved data if an exception occurs.
    """
     
    if text:

        start = time.time()
        utc_start = datetime.now(timezone.utc)
        utc_start = utc_start.strftime("%Y-%m-%d at %H:%M:%S UTC")

        query = Article().search().query("query_string", query=text, fields=["abstract", "title"], default_operator="AND").query("match", doctype=Doctype.ARTICLE)

        if casrn_filter: # Exists casrn to filter
            query = query.query("terms", casrn=casrn_filter)


        try:
            display_articles, full_detail_articles = get_related_documents(query)
            year_counts = get_most_common(query, "year", order={"_key": "asc"})
        except Exception as e:
            return (None, None, None, 
                    status_alert("Failed to fetch articles: " + str(e), False),
            True, True, True, True, True)

        end = time.time()
        runtime = end - start
        status_text = f"{len(display_articles)} articles found in {runtime:.3f} seconds on {utc_start}"

        print(len(display_articles))
        return (display_articles,
                full_detail_articles,
                year_counts,
                status_alert(status_text, True),
                True, True, True, True, True)




@callback(
    Output('document-table', 'rowData'),
    Output('document-table', 'columnState'),
    Output("document-table", "filterModel", allow_duplicate=True),
    Input('related-articles', 'data'),
    prevent_initial_call=True
)
def update_document_table_data(data):
    # Update document table data, sort model and clear filters
    if not data:
        return [], SORT_MODEL, {}

    if len(data) == 0:
        return [], SORT_MODEL, {}

    return data, SORT_MODEL, {}


@callback(
    Output('year-barchart', 'figure'),
    Output('loading-year', 'data', allow_duplicate=True),
    Input('related-articles', 'data'),
    Input('article-year-counts', 'data'),
    prevent_initial_call=True
)
def update_related_article_table(data, year_counts):
    if not data:
        return None, False

    if len(data) == 0: # No data
        return None, False

    data = pd.DataFrame(data)

    # Year histogram
    df = pd.DataFrame(year_counts.items(), columns=['Year', 'Count'])
    year_barchart = px.bar(df, "Year", "Count",  labels={"Count": "Number of Articles"})

    return year_barchart, True


@callback(
    Output('articles-spans-entities', 'data'),
    Output('loading-ner', 'data', allow_duplicate=True),
    Output('loading-span-text', 'data', allow_duplicate=True),
    Input('related-articles', 'data'),
    prevent_initial_call=True
)
def load_spans_entities(data):
    """
    Load named-entity statistics for the current article set.

    Extracts entity label frequencies across all retrieved articles.

    Args:
        data (list[dict]): Display article data.

    Returns:
        tuple:
            - Entity count data.
            - Loading state for NER visualizations.
            - Loading state for span visualizations.
    """

    if not data:
        return None, False, False

    data = pd.DataFrame(data)
    doc_ids = data["id"].tolist()
    spans_entities = get_spans_and_entity_counts(SpanTypes.NAMED_ENTITY, doc_ids)
         
    return spans_entities, True, True

def get_span_pairs(doc_ids, text, limit: int=10):
    """
    Find entities that co-occur with a specified entity.

    Retrieves sentences containing the target normalized entity text,
    identifies additional entities occurring in those same sentences,
    and returns their frequency counts.

    Args:
        doc_ids (list[str]): Article identifiers to search.
        text (str): Normalized span text serving as the seed entity.
        limit (int, optional): Maximum number of related entities to
            retrieve. Defaults to 10.

    Returns:
        tuple[set[str], dict]:
            - Unique related entity texts.
            - Mapping of entity text to occurrence count.
    """

    span_query = Span().search().query("terms", article_id=doc_ids).query("match", doctype="span").query("match", normalized_text=text).exclude("terms", label=["SUBJECT", "VERB", "OBJECT"])
    retrieve_spans = list(span_query.scan())

    related_sentence_ids = set()
    for span in tqdm(retrieve_spans, desc="adding text to span set"):
        related_sentence_ids.add(span.sentence_id)

    related_spans = Span().search().query("terms", sentence_id=related_sentence_ids).query("match", doctype="span").exclude("terms", label=["SUBJECT", "VERB", "OBJECT"]).exclude("term", normalized_text=text)
    most_common_related_spans = get_most_common(related_spans, "normalized_text", 50)
    span_set = set()
    for span, _ in most_common_related_spans.items():
        span_set.add(span)

    return span_set, most_common_related_spans


def highlight_neighbours_nodes_and_edges(elements, source_id, highlight=True):
    """
    Apply Cytoscape styling classes to a node and its neighbours.

    Marks the selected node, connected nodes, and connecting edges to
    visually emphasize relationships within the graph.

    Args:
        elements (list[dict]): Cytoscape element definitions.
        source_id (str): Identifier of the selected node.
        highlight (bool, optional): Whether neighbour nodes should be
            highlighted. Defaults to True.

    Returns:
        list[dict]: Updated Cytoscape elements.
    """

    connected_nodes = []
    for element in elements:
        data = element.get("data", {})

        if data.get("id") == source_id:
            element["classes"] = "main" 
        elif data.get("source") == source_id:
            element["classes"] = "connected_edge" if highlight else "edge"
            connected_nodes.append(data.get("target"))
        elif data.get("target") == source_id:
            element["classes"] = "connected_edge" if highlight else "edge"
            connected_nodes.append(data.get("source"))
        elif "id" in data:
            element["classes"] = "node"
        elif "source" in data and "target" in data:
            element["classes"] = "edge"

    if highlight:
        for element in elements:
            data = element.get("data", {})

            if data.get("id") in connected_nodes:
                element["classes"] = "neighbour"

    return elements


@callback(
    Output("span-cytoscape", "children"),
    Output("expanded-spans", "data", allow_duplicate=True),
    Input("related-articles", "data"),
    Input("span-text-barchart", "clickData"),
    prevent_initial_call=True
)
def update_span_cytoscape_by_span_barchart(articles, clicked_bar):
    """
    Create a co-occurrence network from a selected entity.

    Generates a Cytoscape graph showing entities that occur in the
    same sentences as the entity selected in the span frequency chart.

    Args:
        articles (list[dict]): Current article dataset.
        clicked_bar (dict): Plotly click event data.

    Returns:
        tuple:
            - Cytoscape graph component.
            - List of expanded graph nodes.
    """

    if not clicked_bar or not articles:
        return html.Span("Select a label on the above graph to show relations"), []

    articles = pd.DataFrame(articles)
    doc_ids = articles["id"].tolist()

    selected_span = str(clicked_bar["points"][0].get("x"))

    unique_spans, pair_counts = get_span_pairs(doc_ids, selected_span)

    node_edges_data =  [{'data': {'id': selected_span, "label": selected_span,}}]
    node_edges_data += [{'data': {'id': span, 'label': span}} for span in unique_spans]
    node_edges_data += [{'data': {'source': selected_span, 'target': span, "width": max(1, math.log10(count) * 3)}} for span, count in pair_counts.items()]

    node_edges_data = highlight_neighbours_nodes_and_edges(node_edges_data, selected_span, highlight=False)

    return html.Div([
        html.Span("Click on any node to expand the network chart. Reset the graph by clicking on one of the bar in the above chart."),
        cyto.Cytoscape(id="span-cytoscape-graph", 
                          elements=node_edges_data, 
                          layout={"name": "cose", "nodeRepulsion": 40000, "idealEdgeLength": 200, "avoidOverlap": True, "nodeDimensionsIncludeLabels": True,}, 
                          style={"height": "100%", "width": "100%"}, 
                          stylesheet=[
                            {
                                "selector": "edge", 
                                "style": {
                                    "width": "data(width)"
                                }
                            }, 
                            {
                                "selector": "node",
                                "style": {
                                    "label": "data(label)"
                                }
                            },
                            {
                                "selector": ".connected_edge",
                                "style": {
                                    "line-color": "#6e6de7",
                                    "width": "data(width)"
                                }
                            },
                            {
                                "selector": ".neighbour",
                                "style": {
                                    "background-color": "#ff851b",
                                    "label": "data(label)"
                                }
                            },
                            {
                                "selector": ".main", 
                                "style": {
                                    "background-color": "#6e6de7", 
                                    "label": "data(label)"
                                }
                            }
                        ])
    ], style={
        "height": "500px", 
        "minHeight": "200px", 
        "resize": "vertical", 
        "overflow": "auto"
    }), [selected_span]


@callback(
    Output("span-cytoscape-graph", "elements"),
    Output("expanded-spans", "data", allow_duplicate=True),
    State("span-cytoscape-graph", "elements"),
    State("related-articles", "data"),
    State("expanded-spans", "data"),
    Input("span-cytoscape-graph", "tapNodeData"),
    prevent_initial_call=True
)
def expand_cytograph_after_clicking_on_a_node(exisitng_elements, articles, expanded_spans, tapped_node_data):
    """
    Expand the Cytoscape graph from a selected node.

    Loads additional entity relationships for the clicked node and
    appends them to the existing graph. If the node was previously
    expanded, only highlighting is updated.

    Returns:
        tuple:
            - Updated Cytoscape elements.
            - Updated list of expanded nodes.
    """

    if not articles:
        return dash.NoUpdate()

    if not tapped_node_data:
        return dash.NoUpdate()

    if tapped_node_data["id"] in expanded_spans:
        return highlight_neighbours_nodes_and_edges(exisitng_elements, tapped_node_data["id"]), dash.NoUpdate()

    elements = exisitng_elements

    element_labels = [
        element["data"]["label"]
        for element in exisitng_elements
        if "label" in element["data"]
    ]

    articles = pd.DataFrame(articles)
    doc_ids = articles["id"].tolist()

    clicked_node_name = tapped_node_data["id"]
    unique_spans, pair_counts = get_span_pairs(doc_ids, clicked_node_name)

    node_edges_data = [{'data': {'id': span, 'label': span}} for span in unique_spans if span not in element_labels]
    node_edges_data += [{'data': {'source': clicked_node_name, 'target': span, "width": max(1, math.log10(count) * 3)}} for span, count in pair_counts.items()]

    elements += node_edges_data
    elements = highlight_neighbours_nodes_and_edges(elements, clicked_node_name)
    expanded_spans.append(clicked_node_name)
    return elements, expanded_spans


@callback(
    Output('ner-barchart', 'figure'),
    Input('articles-spans-entities', 'data'),
    prevent_initial_call=True
)
def update_ner_histogram(spans_entities):
    if not spans_entities:
        return None

    spans_entities = pd.DataFrame(spans_entities, columns=['Label', "Count"])
    spans_entities["Label"] = spans_entities["Label"].apply(lambda x: x.replace("_", " ").title())
    ner_barchart = px.bar(spans_entities, "Label", "Count",  labels={"Count": "Total Occurrences"})

    return ner_barchart


@callback(
    Output("span-text-dropdown", "options"), 
    Output("span-text-dropdown", "value"), 
    Input("articles-spans-entities", "data"),
    prevent_initial_call=True
)
def get_span_text_dropdown_options(spans_entities):
    if not spans_entities:
        return dash.NoUpdate()

    spans_entities = pd.DataFrame(spans_entities, columns=['Label', "Count"])
    options = [{"label": label.replace("_", " ").title(), "value": label.upper()} for label in spans_entities["Label"]]

    options = sorted(options, key=lambda x: x["label"])
    return options, options[0]["value"]
    

@callback(
    Output("span-text-barchart", "figure", allow_duplicate=True), 
    Input('related-articles', 'data'),
    Input("span-text-dropdown", "value"), 
    prevent_initial_call=True
)
def update_span_text_barchart(articles, ner_span):
    if not articles:
        return None
    
    if not ner_span:
        return dash.NoUpdate()

    articles = pd.DataFrame(articles)
    doc_ids = articles["id"].tolist()

    ner_label = NERLabels[ner_span]
    df = pd.DataFrame(get_normalized_text_counts(doc_ids, SpanTypes.NAMED_ENTITY, ner_label), columns=["Label", "Count"])

    bar_chart = px.bar(df, "Label", "Count", labels={"Label": "Entity Text", "Count": "Total Occurrences"})

    return bar_chart
    

@callback(
    Output("document-table-message-span", 'children'),
    Input("document-table", "rowData"),
    Input("document-table", "filterModel"),
    Input("document-table", "paginationInfo"),
    Input("document-table", "virtualRowData"),
    State("document-table", "paginationInfo"),
    prevent_initial_call=True
)
def update_table_message(raw_documents_list, filterModel, pagination_info, filtered_data, pagination):
    """
    Generate the article table status message.

    Displays the current pagination range, total article count,
    and filtering information.

    Returns:
        str: User-facing table summary message.
    """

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


def get_substance_names(casrn: str) -> list[str]:
    """Retrieve substance names from the CMP Inventory API"""

    url = f"{config.CMP_INVENTORY_URL}substance/{casrn}/names/"

    res = requests.get(url)
    if res.status_code == 200:
        data = res.json()
        return data["results"]
    else:
        raise HTTPError(response=res)


def get_substance_structures(casrn: str) -> list[str]:
    """Retrieve known molecular structures for a substance"""
    url = f"{config.CMP_INVENTORY_URL}substance/{casrn}/structures/"

    res = requests.get(url)
    if res.status_code == 200:
        data = res.json()
        return data["results"]
    else:
        raise HTTPError(response=res)


def get_substance_inventories(casrn: str) -> list[str]:
    """Retrieve a list of internal inventories that contain the substance"""
    url = f"{config.CMP_INVENTORY_URL}substance/{casrn}/inventories/?sourcetype=internal"

    res = requests.get(url)
    if res.status_code == 200:
        data = res.json()
        results = data["results"]

        if "CMP Status" in results:
            results.remove("CMP Status")

        return results
    else:
        raise HTTPError(response=res)


def get_substance_CMP_status(casrn: str) -> dict | None:
    """Retrieve the CMP status of the substance"""
    url = f"{config.CMP_INVENTORY_URL}match/casrn?query={casrn}&doctype=cmp-status"

    res = requests.get(url)
    if res.status_code == 200:
        data = res.json()
        results = data["results"]

        if results:
            return results[0]
        return None
    else:
        raise HTTPError(response=res)


@callback(
    Output('inventory-accordion', 'children', allow_duplicate=True),
    Output('inventory-accordion', 'title', allow_duplicate=True),
    Output('names-accordion', 'children', allow_duplicate=True),
    Output('names-accordion', 'title', allow_duplicate=True),
    Output('structure-accordion', 'children', allow_duplicate=True),
    Output('structure-accordion', 'title', allow_duplicate=True),
    Output('cmp-status-accordion', 'children', allow_duplicate=True),
    Output('cmp-status-accordion', 'title', allow_duplicate=True),
    Output('substance-info-accordion', 'active_item', allow_duplicate=True),
    Input('casrn-input', 'value'),
    prevent_initial_call=True
)
def update_substance_info_by_casrn_input(casrn: str):
    return update_substance_info(casrn)


@callback(
    Output('inventory-accordion', 'children', allow_duplicate=True),
    Output('inventory-accordion', 'title', allow_duplicate=True),
    Output('names-accordion', 'children', allow_duplicate=True),
    Output('names-accordion', 'title', allow_duplicate=True),
    Output('structure-accordion', 'children', allow_duplicate=True),
    Output('structure-accordion', 'title', allow_duplicate=True),
    Output('cmp-status-accordion', 'children', allow_duplicate=True),
    Output('cmp-status-accordion', 'title', allow_duplicate=True),
    Output('substance-info-accordion', 'active_item', allow_duplicate=True),
    Input("top-casrn-barchart", "clickData"),
    prevent_initial_call=True
)
def update_substance_info_by_click_text_search_casrn_bar(clicked_bar):
    if clicked_bar: 
        casrn = clicked_bar["points"][0].get("x")

        return update_substance_info(casrn)

    else:
        return update_substance_info("")


@callback(
    Output("substance-info-heading", "children"),
    Input("top-casrn-barchart", "clickData"), 
    prevent_initial_call=True
)
def update_substance_info_heading_after_clicking_top_casrn_bar(clicked):
    if clicked:
        clicked_item = clicked["points"][0].get("x")

        return f"{clicked_item} Substance Info"


@callback(
    Output("top-casrn-barchart", "figure", allow_duplicate=True),
    State("top-casrn-barchart", "figure"),
    Input("top-casrn-barchart", "clickData"), 
    prevent_initial_call=True
)
def highlight_clicked_top_casrn_bar_after_clicking(figure, clicked):

    if clicked:

        clicked_item = clicked["points"][0].get("x")
        clicked_index = clicked["points"][0].get("pointNumber")

        chart_data = figure["data"][0]["x"]
        bar_colours = ["#636EFA" for _ in range(len(chart_data))]

        bar_colours[clicked_index] = "green"

        patched_figure = Patch()
        patched_figure["data"][0]["marker"]["color"] = bar_colours

        return patched_figure


def update_substance_info(casrn: str):
    casrn = casrn_preprocessing.clean_casrn(casrn)
    if casrn and casrn_preprocessing.validate_casrn(casrn):

        inventories = get_substance_inventories(casrn)
        names = get_substance_names(casrn)
        structures = get_substance_structures(casrn)

        # Handle CMP status accordion 
        cmp_status = get_substance_CMP_status(casrn)
        if cmp_status:
            content = [html.A(cmp_status["assessment_document"], target="_blank", href=cmp_status["assessment_document_url"]), 
                [html.B("Prioritization Mechanism: "), html.Span(cmp_status.get("prioritization_mechanism"))],
                [html.B("Proposed/Final Conclusion: "), html.Span(cmp_status.get("proposed_or_final_conclusion"))],
                [html.B("Status of Publication: "), html.Span(cmp_status.get("status_of_publication"))]
                ]
            cmp_children = standard_list(content)
            cmp_title = html.Span(["CMP Status ", html.I(className="bi bi-circle-fill me-2 text-success"),])
                
        else:
            cmp_children = html.Span("No records of CMP status available for this substance")
            cmp_title = html.Span(["CMP Status ", html.I(className="bi bi-circle-fill me-2 text-danger")])

        open_accordion = "names-accordion"

        return (standard_list(inventories),
                f"GC Inventories ({len(inventories)})",
                standard_list(names),
                f"Names ({len(names)})",
                standard_list(structures),
                f"Structure ({len(structures)})",
                cmp_children,
                cmp_title,
                open_accordion)
    return (
        html.Span(""),
        "GC Inventories",
        html.Span(""),
        "Names",
        html.Span(""),
        "Structure",
        html.Span(""),
        "CMP Status",
        'names-accordion')


@callback(
    Output('substance-image', 'src', allow_duplicate=True),
    State('casrn-input', 'value', allow_optional=True),
    State("top-casrn-barchart", "clickData", allow_optional=True),
    Input('substance-image-menu', 'value'),
    prevent_initial_call=True
)
def update_substance_image_by_casrn(casrn, clicked, option):
    if not casrn:
        casrn = clicked["points"][0].get("x")

    return update_substance_image(casrn, option)

def update_substance_image(casrn: str, option: str):
    casrn = casrn_preprocessing.clean_casrn(casrn)
    if casrn and casrn_preprocessing.validate_casrn(casrn):

        return image.get_image_path(casrn, option)



@callback(
    Output("download-xlsx", "data"),
    State('full-detail-articles', 'data'),
    State('casrn-input', 'value'),
    Input("export-button", "n_clicks"),
    prevent_initial_call=True
)
def download_xlsx(articles, casrn, n_clicks):
    """Export all retrieved articles to an Excel workbook."""

    if articles:

        output = ExcelOutput()

        xlsx_bytes = output.load(articles)

        return dcc.send_bytes(lambda file: file.write(xlsx_bytes), f"{casrn}_articles.xlsx")

    print("article is empty")


@callback(
    Output("download-json", "data"),
    State('full-detail-articles', 'data'),
    State('casrn-input', 'value'),
    Input("export-json-button", "n_clicks"),
    prevent_initial_call=True
)
def download_json(articles, casrn, n_clicks):
    """Export all retrieved articles to a JSON file."""

    if articles:

        json_article = json.dumps(articles, indent=2).encode("utf-8")

        return dcc.send_bytes(lambda file: file.write(json_article), f"{casrn}_articles.json")

    print("article is empty")


@callback(
    Output("download-filtered-json", "data"),
    State("document-table", "virtualRowData"),
    State("full-detail-articles", "data"),
    State('casrn-input', 'value'),
    Input("export-filtered-json-button", "n_clicks"),
    prevent_initial_call=True
)
def download_filtered_json(filtered_articles, full_detail_articles, casrn, n_clicks):
    """Export all retrieved articles to a JSON file.""" 

    if filtered_articles:
        article_ids = pd.DataFrame(filtered_articles)["id"]
        export_articles = {a_id: full_detail_articles[a_id] for a_id in article_ids}

        json_articles = json.dumps(export_articles, indent=2).encode("utf-8")

        return dcc.send_bytes(lambda file: file.write(json_articles), f"{casrn}_filtered_articles.json")

    print("article is empty")


@callback(
    Output("download-filtered-xlsx", "data"),
    State("document-table", "virtualRowData"),
    State("full-detail-articles", "data"),
    State('casrn-input', 'value'),
    Input("export-filtered-button", "n_clicks"),
    prevent_initial_call=True
)
def download_filtered_xlsx(filtered_articles, full_detail_articles, casrn, n_clicks):
    """Export currently filtered articles to an Excel workbook."""

    if filtered_articles:
        article_ids = pd.DataFrame(filtered_articles)["id"]
        export_articles = [full_detail_articles[a_id] for a_id in article_ids]
        output = ExcelOutput()

        xlsx_bytes = output.load(export_articles)

        return dcc.send_bytes(lambda file: file.write(xlsx_bytes), f"{casrn}_filtered_articles.xlsx")

    print("article is empty")


@callback(
    Output("document-table", "filterModel", allow_duplicate=True),
    Output("year-barchart", "figure", allow_duplicate=True),
    State("document-table", "filterModel"),
    State("year-barchart", "figure"),
    Input("clear-year-button", "n_clicks"),
    prevent_initial_call=True
)
def clear_year_graph_filter(filter_model, figure, n_clicks):
    """Clear year-based filters and reset bar chart highlighting."""

    filter_model["year"] = {}
    chart_data = figure["data"][0]["x"]
    patched_figure = Patch()
    patched_figure["data"][0]["marker"]["color"]= ["#636EFA" for _ in range(len(chart_data))]

    return filter_model, patched_figure
    

@callback(
    Output("document-table", "filterModel", allow_duplicate=True),
    Output("year-barchart", "figure", allow_duplicate=True),
    State("document-table", "filterModel"),
    State("year-barchart", "figure"),
    Input("year-barchart", "clickData"),
    prevent_initial_call=True
)
def click_and_filter_by_year_graph(filter_model, figure, clicked):
    """Add or remove year filters based on user interaction with the article year histogram."""

    if clicked and figure:

        clicked_year = int(clicked["points"][0].get("x"))
        clicked_index = clicked["points"][0].get("pointNumber")

        existing_year_filter = filter_model.get("year")
        existing_highlighted_index = figure["data"][0]["marker"]["color"]

        year_filter = {
            "filterType": "number", 
            "operator": "OR", 
            "conditions": []
        }

        chart_data = figure["data"][0]["x"]

        if isinstance(existing_highlighted_index, str):
            existing_highlighted_index = ["#636EFA" for _ in range(len(chart_data))]

        if existing_year_filter:

            if "conditions" in existing_year_filter:
                    year_to_filter = existing_year_filter["conditions"]
            else:
                year_to_filter = [existing_year_filter]

            filtering_years = [
                item["filter"]
                for item in year_to_filter
            ]

            if clicked_year in filtering_years: # Deselect the bar 

                existing_highlighted_index[clicked_index] = "#636EFA"

                patched_figure = Patch()
                patched_figure["data"][0]["marker"]["color"] = existing_highlighted_index

                year_filter["conditions"] = [d for d in existing_year_filter["conditions"] if d["filter"] != clicked_year ]
                if len(year_filter["conditions"]) == 0: # TODO: add .get("year", []) as conditions now include id
                    filter_model.pop("year", None)
                else:
                    filter_model["year"] = year_filter
                return filter_model, patched_figure
            else:
                year_filter["conditions"] = year_to_filter

        # Update the colour of the selected bar 
        existing_highlighted_index[clicked_index] = "green"
  
        patched_figure = Patch()
        patched_figure["data"][0]["marker"]["color"] = existing_highlighted_index

        year_filter["conditions"].append({
            "filter": clicked_year, 
            "filterType": "number", 
            "type": "equals"
        })

        filter_model["year"] = year_filter

        return filter_model, patched_figure

    return dash.no_update


@callback(
    Output("span-text-barchart", "figure", allow_duplicate=True),
    Output("document-table", "filterModel", allow_duplicate=True),
    Output("filtering-spans", "data", allow_duplicate=True),
    State("document-table", "filterModel"),
    State("span-text-barchart", "figure"),
    Input("clear-span-button", "n_clicks"),
    prevent_initial_call=True
)
def clear_span_graph_filter(filter_model, figure, n_clicks):
    """Clear entity-based article filters and reset chart highlighting."""

    chart_data = figure["data"][0]["x"]
    patched_figure = Patch()
    patched_figure["data"][0]["marker"]["color"]= ["#636EFA" for _ in range(len(chart_data))]

    filter_model.pop("id", None)

    return patched_figure, filter_model, []
    

@callback(
    Output("document-table", "filterModel", allow_duplicate=True),
    Output("span-text-barchart", "figure", allow_duplicate=True),
    Output("filtering-spans", "data", allow_duplicate=True),
    State("document-table", "filterModel"),
    State("span-text-barchart", "figure"),
    State("filtering-spans", "data"), 
    State("related-articles", "data"),
    Input("span-text-barchart", "clickData"),
    prevent_initial_call=True
)
def click_and_filter_by_span_graph(filter_model, figure, filtering_spans, articles, clicked): # TODO: add doc_id 
    """Filter articles by selected entity values from the span frequency chart and synchronize chart highlighting with table filters."""
    
    if clicked and figure and articles:

        articles = pd.DataFrame(articles)
        doc_ids = articles["id"].tolist()

        clicked_span = clicked["points"][0].get("x")
        clicked_index = clicked["points"][0].get("pointNumber")

        existing_id_filter = filter_model.get("id")
        existing_highlighted_index = figure["data"][0]["marker"]["color"]

        id_filter = {
            "filterType": "text", 
            "operator": "OR", 
            "conditions": []
        }

        chart_data = figure["data"][0]["x"]

        if isinstance(existing_highlighted_index, str):
            existing_highlighted_index = ["#636EFA" for _ in range(len(chart_data))]

        if existing_id_filter:

            if "conditions" in existing_id_filter:
                id_to_filter = existing_id_filter["conditions"]
            else:
                id_to_filter = [existing_id_filter]


            if clicked_span in filtering_spans: # Deselect the bar 
                filtering_spans.remove(clicked_span)

                # Get new set of article_ids
                query = Span().search().query("terms", article_id=doc_ids).query("match", doctype="span").query("terms", normalized_text=filtering_spans).exclude("terms", label=["SUBJECT", "VERB", "OBJECT"])
                filtered_doc_ids = {span.article_id for span in list(query.scan())}

                existing_highlighted_index[clicked_index] = "#636EFA"

                patched_figure = Patch()
                patched_figure["data"][0]["marker"]["color"] = existing_highlighted_index

                id_filter["conditions"] = [
                    {
                        "filter": doc_id, 
                        "filterType": "number", 
                        "type": "equals"
                    }
                    for doc_id in filtered_doc_ids
                ]
                if len(id_filter["conditions"]) == 0:
                    filter_model.pop("id", None)
                else:
                    filter_model["id"] = id_filter
                return filter_model, patched_figure, filtering_spans
            else:
                id_filter["conditions"] = id_to_filter


        # Update the colour of the selected bar 
        existing_highlighted_index[clicked_index] = "green"
  
        patched_figure = Patch()
        patched_figure["data"][0]["marker"]["color"] = existing_highlighted_index

        filtering_spans.append(clicked_span)
        
        # Get new set of article_ids
        query = Span().search().query("terms", article_id=doc_ids).query("match", doctype="span").query("terms", normalized_text=filtering_spans).exclude("terms", label=["SUBJECT", "VERB", "OBJECT"])
        filtered_doc_ids = {span.article_id for span in list(query.scan())}

        id_filter["conditions"] = [
            {
                "filter": doc_id, 
                "filterType": "number", 
                "type": "equals"
            }
            for doc_id in filtered_doc_ids
        ]

        filter_model["id"] = id_filter

        return filter_model, patched_figure, filtering_spans

    return dash.no_update


@callback(
    Output("casrn-filter", "options"), 
    Input("related-articles-casrns", "data")
)
def update_casrn_filter_options(casrns):
    return casrns


@callback(
    Output("top-casrn-barchart", "figure"), 
    Input("article-casrn-counts", "data")
)
def update_top_casrn_barchart(casrn_counts):

    if not casrn_counts:
        return None
    
    df = pd.DataFrame(casrn_counts.items(), columns=["CASRN", "Count"])
    barchart = px.bar(df, "CASRN", "Count", labels={"Count": "Number of Articles"})
    barchart.update_xaxes(type="category")

    return barchart
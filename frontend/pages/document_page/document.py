import pprint
from collections import defaultdict

import dash
import pandas as pd
import plotly.express as px
from dash import Input, Output, State, callback, dcc, html

import frontend.components.general.custom_components as du
from db import queries
from db.enums import Doctype, NERLabels, SpanTypes
from frontend.app_settings import BASE_URL
from frontend.components import data_table
from frontend.pages.document_page import (
    abstract_display,
    label_count_bar_chart,
    metadata_card,
    stats_display,
)

dash.register_page(__name__, path_template="/document/<article_id>")

def get_no_document_layout(article_id):
    """
    Generate a 404-style layout when the requested document cannot be found.

    Args:
        article_id (str): The article identifier supplied in the URL.

    Returns:
        html.Div: A Dash component displaying an error message and a link
            back to the home page.
    """
    
    return html.Div([
        html.H1("404 Not Found"), 
        html.P(f"No records of document with id {article_id}"), 
        dcc.Link("Back to home", href=BASE_URL)
    ])


def merge_intervals(intervals):
    """
    Merge overlapping character intervals.

    Intervals are sorted by start position and any overlapping ranges
    are combined into a single interval.

    Args:
        intervals (list[tuple[int, int]]): List of (start, end)
            character index tuples.

    Returns:
        list[tuple[int, int]]: Sorted list of merged intervals.

    Example:
        >>> merge_intervals([(0, 5), (3, 8), (10, 12)])
        [(0, 8), (10, 12)]
    """
    intervals = sorted(intervals)

    merged = [intervals[0]]

    for start, end in intervals[1:]:
        last_start, last_end = merged[-1]

        if start <= last_end:
            merged[-1] = (last_start, end)
        else:
            merged.append((start, end))

    return merged


def get_presentable_abstract(sentences):
    

    markdown_abstract = ""

    for sentence in sentences:
        spans = sentence.spans
        original = sentence.text
        markdown_sentence = ""

        if spans:
            merged = merge_intervals([(span.start_char, span.end_char) for span in spans])
            last_end = 0
            for start, end in merged:
                bolded = "**" + original[start:end] + "**"
                markdown_sentence += original[last_end:start] + bolded
                last_end = end 
            
            markdown_sentence += original[last_end:]
        else:
            markdown_sentence = original
    

        markdown_abstract = f"{markdown_abstract} {markdown_sentence}"
    
    return markdown_abstract
        


def layout(**kwargs):
    try:
            
        article_id = kwargs.get("article_id")

        if not article_id:
            return get_no_document_layout("None")

        document = queries.Article.get(id=article_id)
        pprint.pprint(kwargs)
        
        if not document:
            return get_no_document_layout(article_id)

        document_ids = list(queries.ArticleIdentifier().search()
                            .query("match", article_id=article_id)
                            .query("match", doctype=Doctype.ARTICLE_IDENTIFIER)
                            )

        
        return html.Div([
            dcc.Store(id="document-id", data=article_id),
            dcc.Store(id="label-counts"),
            dcc.Store(id="ner-value-counts"),
            dcc.Store(id="svo-value-counts"),
            du.heading(document.title), 
            metadata_card(document, document_ids),
            stats_display()
        ])
    except Exception as e:
        print(e)

    
@callback(
    Output('doc-span-text-dropdown', 'options'), 
    Output('doc-span-text-dropdown', 'value'), 
    Input("document-id", "data"), 
)
def update_label_counts(article_id):
    """
    Populate the entity-label dropdown for the current document.

    Returns the available NER labels and selects the first label by
    default.
    """
    if not article_id:
        return dash.NoUpdate()
    label_counts = queries.get_spans_and_entity_counts(SpanTypes.NAMED_ENTITY, article_id)

    
    df = pd.DataFrame(label_counts, columns=["Label", "Count"])
    options = [{"label": label.replace("_", " ").title(), "value": label.upper()} for label in df["Label"]]
    options = sorted(options, key=lambda x: x["label"])
    
    return options, options[0]["value"]


@callback(
    Output('doc-span-text-barchart', 'figure', allow_duplicate=True),
    State("document-id", "data"),
    Input('doc-span-text-dropdown', 'value'), 
    prevent_initial_call=True
)
def update_span_stats_barchart(doc_id, span):
    """
    Update the entity frequency bar chart for the selected NER label.

    Args:
        doc_id (str): Document identifier.
        span (str): Selected NER label.

    Returns:
        plotly.graph_objects.Figure: Bar chart showing normalized text
        frequency counts.
    """
    if not span:
        return dash.no_update

    ner_label = NERLabels[span]
    df = pd.DataFrame(queries.get_normalized_text_counts(doc_id, SpanTypes.NAMED_ENTITY, ner_label), columns=["Label", "Count"])

    bar_chart = px.bar(df, "Label", "Count")

    return bar_chart


@callback(
    Output("document-abstract", "children"), 
    Input("document-id", "data")
)
def update_document_abstract(document_id):
    """
    Generate the document abstract display with entity annotations.

    Retrieves document sentences and associated spans, groups spans by
    sentence, and renders the highlighted abstract section.
    """
    sentences = list(queries.SentenceSearch().search()
                     .query("match", article_id=document_id).scan()
                )   
    spans = list(queries.SpanSearch().search()
                 .query("match", article_id=document_id)
                 .exclude("terms", label=["SUBJECT", "VERB", "OBJECT"])
                 .scan())

    grouped_spans = defaultdict(list)
    for span in spans: 
        grouped_spans[span.sentence_id].append(span)
    return abstract_display(grouped_spans, sentences)

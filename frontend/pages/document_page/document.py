import dash
import pandas as pd
from dash import Input, Output, callback, dcc, html

import frontend.components.general.custom_components as du
from db import queries
from frontend.app_settings import BASE_URL
from frontend.components import data_table
from frontend.pages.document_page import (
    abstract_display,
    metadata_card,
    stats_display,
)

dash.register_page(__name__, path_template="/document/<id>")

def get_no_document_layout(id):
    
    return html.Div([
        html.H1("404 Not Found"), 
        html.P(f"No records of document with id {id}"), 
        dcc.Link("Back to home", href=BASE_URL)
    ])

def merge_intervals(intervals):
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
        


def layout(id=None, **unknown_queries):

    document = queries.ArticleSearch.search(filter={"_id": id})
    
    if not document:
        return get_no_document_layout(id)

    document_ids = document.identifiers

    
    return html.Div([
        dcc.Store(id="document-id", data=id),
        dcc.Store("label-counts"),
        dcc.Store("ner-value-counts"),
        dcc.Store("svo-value-counts"),
        du.heading(document.title), 
        metadata_card(document, document_ids),
        stats_display()
    ])

    
@callback(
    Output("label_counts_accordion", "children"), 
    Output("ner_counts_accordion", "children"),
    Output("svo_counts_accordion", "children"),
    Output("label-counts", "data"), 
    Output("ner-value-counts", "data"), 
    Output("svo-value-counts", "data"),
    Input("document-id", "data")
)
def update_label_counts(id):

    document_stats = queries.get_span_label_counts([id]) # TOFIX: Could be a wrong data structure 

    label_counts = document_stats.get("label_counts")
    ner_value_counts = document_stats.get("ner_value_counts")
    svo_value_counts = document_stats.get("svo_value_counts")


    label_p = [html.P(
        f"{label}: {count}"
    ) for label, count in label_counts]

    label_counts_dict = [
        {"label": label, "count": count}
        for label, count in label_counts
    ]

    # Format NER labels
    ner_p = []
    ner_counts_dict = []
    for label, item in ner_value_counts.items():
        if not item:
            continue 

        ner_p.append(html.P(label))
        for term, count in item:
            ner_p.append(html.P(f"{term}: {count}", className="ms-4"))
            ner_counts_dict.append({"term": term, "count": count, "label": label})


    svo_p = []
    svo_counts_dict = []
    for label, item in svo_value_counts.items():
        if not item:
            continue 

        ner_p.append(html.P(label))
        for term, count in item:
            ner_p.append(html.P(f"{term}: {count}", className="ms-4"))
            svo_counts_dict.append({"term": term, "count": count, "label": label})
    
    return label_p, ner_p, svo_p, label_counts_dict, ner_counts_dict, svo_counts_dict


@callback(
    Output("document-abstract", "children"), 
    Input("document-id", "data")
)
def update_document_abstract(document_id):
    print("Getting abstract:", document_id)
    sentences = queries.get_document_sentences(document_id)
    return abstract_display(sentences)


@callback(
    Output('label-stats-table', 'children'), 
    Input('stats-tabs', 'value'), 
    Input('label-counts', 'data'), 
    Input('ner-value-counts', 'data'), 
    Input('svo-value-counts', 'data'),
    prevent_initial_callback=True
)
def update_stats_table(stats, label_counts, ner_value_counts, svo_value_counts):
    
    if stats == "label-counts":
        df = pd.DataFrame(label_counts)
        return data_table(df, display_columns=["label", "count"])
    else:
        df = pd.DataFrame(ner_value_counts)   
        return data_table(df, display_columns=["label", "term", "count"])
    
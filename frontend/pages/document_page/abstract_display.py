import re

import dash_bootstrap_components as dbc
from dash import dcc, html
from spacy import displacy
from spacy.lang.en import English

from db.models import Sentence

SPANS_COLOURS = {
    "ADVERSE_EFFECT": "#D9361E", 
    "DOSE_FREQUENCY": "#7aecec", 
    "DOSE_QUANTITY": "#7aecec", 
    "ENDPOINT": "#bfeeb7", 
    "EXPERIMENT_TYPE": "#bfeeb7", 
    "EXPOSURE_DURATION": "#feca74", 
    "ROUTE_OF_EXPOSURE": "#feca74",
    "GENERATION": "#ff9561", 
    "GUIDELINE": "#ff9561", 
    "SEX": "#aa9cfc", 
    "SPECIES" "#aa9cfc"
    "OBSERVATION": "#bfe1d9", 
    "POD_CRITICAL_EFFECT": "#9cc9cc", 
    "POD_DOSE_QUANTITY": "#9cc9cc", 
    "POD_NAME": "#ffeb80", 
    "TEST_ARTICLE": "#ff8197", 
    "TREND": "#f0d0ff",
    "OBJECT": "#e4e7d2", 
    "SUBJECT": "#e4e7d2", 
    "VERB": "#e4e7d2"
}

nlp = English()

def merge_intervals(intervals):
    intervals = sorted(intervals)

    merged = [intervals[0]]

    for start, end in intervals[1:]:
        last_start, last_end = merged[-1]

        if start <= last_end:
            merged[-1] = (last_start, max(last_end, end))
        else:
            merged.append((start, end))

    return merged

def get_presentable_abstract(sentence: Sentence):

    spans = sentence.spans
    text = sentence.text

    if spans:

        entities = {"text": text, "tokens": [], "spans": []}

        entities["tokens"] = [token.text for token in nlp.tokenizer(text)]

        for span in spans:
            entities["spans"].append(
                {"start_token": span.start, "end_token": span.end, "label": span.label}
            )

        try:
            highlighted = displacy.render(entities, style="span", page=False, manual=True, minify=True, options={"colors": SPANS_COLOURS})
            highlighted = re.sub(r"</span>", r"</span> ", highlighted) # Adding spacing between span and standard paragraph
        except Exception as e:
            print(e)

        print(highlighted)
        return dcc.Markdown(highlighted, dangerously_allow_html=True)
    else:
        return html.Span(text)
    

def layout(abstract: list[Sentence]) -> html.Div:

    return html.Div([
        dbc.Row(
            dbc.Col(
                get_presentable_abstract(sentence)
            )
        )
        for sentence in abstract
    ], className="gap-3")
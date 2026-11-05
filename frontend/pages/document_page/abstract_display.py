
import dash_bootstrap_components as dbc
from dash import html
from spacy.lang.en import English

from db.models import Sentence, Span
from frontend.components import presentable_nlp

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



def layout(spans: dict[list[Span]], abstract: list[Sentence]) -> html.Div:

    return html.Div([
        dbc.Row(
            dbc.Col(
                presentable_nlp(spans.get(sentence.meta.id), sentence)
            )
        )
        for sentence in abstract
    ], className="gap-3")
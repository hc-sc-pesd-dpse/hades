
import dash_bootstrap_components as dbc
from dash import html
from spacy.lang.en import English

from db.models import Sentence, Span
from frontend.components import presentable_nlp

nlp = English()

def merge_intervals(intervals):
    """
    Merge overlapping character intervals.

    Intervals are first sorted by their start position and then combined
    when they overlap. The resulting intervals are non-overlapping and
    ordered by position.

    Args:
        intervals (list[tuple[int, int]]): List of (start, end) character
            index ranges.

    Returns:
        list[tuple[int, int]]: Merged intervals sorted by start index.

    Example:
        >>> merge_intervals([(0, 5), (3, 8), (10, 12)])
        [(0, 8), (10, 12)]
    """
    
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
            presentable_nlp(spans.get(sentence.meta.id), sentence)
        for sentence in abstract
    ])
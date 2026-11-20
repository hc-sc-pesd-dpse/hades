import os

import dash_bootstrap_components as dbc
from dash import dcc, html


def load_markdown(filename: str, as_span:bool=False, **kwargs) -> str:
    with open(os.path.join('frontend/markdown', filename), 'r') as f:
        s = f.read()
        s = s.format(**kwargs)
        if as_span:
            return html.Span(s)
        return dcc.Markdown(s)

help_modal = dbc.Modal(
    [
        dbc.ModalHeader("Help"), 
        dbc.ModalBody(load_markdown("help.md"))
    ], 
    id="help-modal", is_open=False)


about_modal = dbc.Modal(
    [
        dbc.ModalHeader("About"), 
        dbc.ModalBody(load_markdown("about.md"))
    ], 
    id="about-modal", is_open=False)


stats_modal = dbc.Modal( 
    [
        dbc.ModalHeader("Stats"), 
        dbc.ModalBody("Stats")
    ], 
    id="stats-modal", is_open=False)


feedback_modal = dbc.Modal( [
        dbc.ModalHeader("Provide Feedback"), 
        dbc.ModalBody(load_markdown("feedback.md"))
    ], 
    id="feedback-modal", is_open=False)



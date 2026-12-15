import os

import dash_bootstrap_components as dbc
from dash import dcc, html

from db.queries import get_label_counts, get_record_counts
from frontend.components.general import custom_components as cc


class StaticModal(dbc.Modal):

    @staticmethod
    def load_markdown(filename: str, **kwargs) -> str:
        with open(os.path.join('frontend/markdown', filename), 'r') as f:
            s = f.read()
            s = s.format(**kwargs)
            return dcc.Markdown(s)


    def __init__(self, header, markdown, **kwargs):
        super().__init__(
            children = [
                dbc.ModalHeader(dbc.ModalTitle(header)),
                dbc.ModalBody(self.load_markdown(markdown))
            ],
            size="xl",
            is_open=False,
            **kwargs
        )


help_modal = StaticModal("Help", "help.md", id="help-modal")


about_modal = StaticModal("About", "about.md", id="about-modal")


stats_modal = dbc.Modal(
    [
        dbc.ModalHeader(dbc.ModalTitle("Stats")),
        dbc.ModalBody([
            # html.H3('Model'),
            # html.P('Model version: [to be added]'),
            html.H3('Records'),
            html.P("Overall record counts"),
            cc.table(data=get_record_counts(), bordered=True, striped=True),
            html.P("Overall NER label counts"),
            cc.table(data=get_label_counts(), bordered=True, striped=True),
        ])
    ],
    size="lg", id="stats-modal", is_open=False)


feedback_modal = StaticModal("Feedback", "feedback.md", id="feedback-modal")



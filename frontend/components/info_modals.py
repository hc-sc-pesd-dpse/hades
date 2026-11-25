import os

import dash_bootstrap_components as dbc
from dash import dcc, html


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
        dbc.ModalHeader("Stats"),
        dbc.ModalBody("Stats")
    ],
    id="stats-modal", is_open=False)


feedback_modal = StaticModal("Feedback", "feedback.md", id="feedback-modal")



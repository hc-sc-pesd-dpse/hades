from db.models import Span, Sentence 
import re
from spacy import displacy
from dash import html, dcc
from spacy.lang.en import English

nlp = English()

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

def get_presentable_nlp(spans: list[Span], sentence: Sentence):
    """
    Render a sentence with highlighted NLP entities.

    Converts the provided entity spans into the format expected by
    spaCy's displaCy visualizer and renders the sentence with
    color-coded entity highlighting. If rendering fails, a fallback
    display containing the original text and error details is shown.

    Args:
        spans (list[Span]): Entity spans associated with the sentence.
            Each span must contain character offsets and a label.
        sentence (Sentence): Sentence being rendered.

    Returns:
        html.Div: A Dash component containing either:
            - A displaCy-rendered entity visualization.
            - A fallback error display if rendering fails.
            - The original sentence text if no spans are present.
    """

    text = sentence.text

    if spans:

        entities = {"text": text, "ents": []}


        for span in spans:
            entities["ents"].append({"start": span.start_char, "end": span.end_char, "label": span.label})

            """ entities["spans"].append(
                {"start_token": span.start, "end_token": span.end, "label": span.label}
            ) """

        try:
            highlighted = displacy.render(entities, style="ent", page=False, manual=True, minify=True, options={"colors": SPANS_COLOURS})
        except Exception as e:
            print(e)
            return html.Div([
                html.Span("Unable to render through NLP display"), 
                html.P(e.__repr__()), 
                html.P(text, 
                        style={
                            "backgroundColor": "#f3f4f6",
                            "padding": "10px 12px",
                            "marginBottom": "8px",
                            "borderRadius": "6px",
                            "lineHeight": "1.2",
                        },)
            ])

        return html.Div(
            dcc.Markdown(highlighted, dangerously_allow_html=True), 
            style={
                "backgroundColor": "#f3f4f6",  # light grey
                "padding": "10px 12px",
                "marginBottom": "8px",         # spacing between cells
                "borderRadius": "6px",
            },
        )
    else:
        return html.Div(text, 
                        style={
                            "backgroundColor": "#f3f4f6",
                            "padding": "10px 12px",
                            "marginBottom": "8px",
                            "borderRadius": "6px",
                            "lineHeight": "1.2",
                        },
        )
    
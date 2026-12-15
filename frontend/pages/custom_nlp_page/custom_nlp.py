import base64
import datetime
import io
import time
from datetime import datetime, timezone
from pathlib import Path

import dash
import dash_bootstrap_components as dbc
from bs4 import BeautifulSoup
from dash import Input, Output, State, callback, dcc, html
from grobid_client.grobid_client import GrobidClient
from tqdm import tqdm

import frontend.components.general.custom_components as du
from common import config
from common.utilities import clean_string, remove_html_tags
from db.models import Article
from frontend.components import presentable_nlp
from pipeline.implementation import (
    GenericNERTransformer,
    GrobidExtractor,
    MultiTransformer,
    NERTransformer,
)

dash.register_page(__name__, path="/custom")

transformer = MultiTransformer()
ner_transformer = GenericNERTransformer()
grobid_client = GrobidClient(grobid_server=config.GROBID_URL)

def input_div() -> html.Div:
    return html.Div([
        html.H3("Custom Input"),
        html.Span("Provide text or upload an article as a PDF file"),
        html.Div(dcc.Tabs(id="input-type-tabs", value="text-tab", children=[
                    dcc.Tab(label="Text", value="text-tab", children=text_input_div()),
                    dcc.Tab(label="Upload PDF", value="upload-tab", children=upload_input_div())
                ]), className="mt-3", style={
                    "height": "450px",
                    "display": "flex",
                    "flexDirection": "column"
                }),
        dbc.Button("Submit", color="primary", className="me-1 w-100", id="submit-button", style={
            "height": "60px"
        }),
        html.Div(id="tab-content", style={
            "margin-top": "10px"
        })
    ], className="mb-10 p-2")


def text_input_div() -> html.Div:
    return html.Div([
        dcc.Textarea(id="custom-text-textarea",
                    placeholder="Type your text here", style={
                    "height": "350px",
                    "width": "100%",
                    "padding": "12px",
                    "resize": "none",
                },),
    ])

def upload_input_div() -> html.Div:
    return html.Div([
        dcc.Upload(
            id="upload-file",
            children=html.Div([
                html.Span("Drag and Drop or "), html.A( "Select File", href="#")
            ]),
            style={
                "height": "100%",
                'lineHeight': '60px',
                'borderWidth': '1px',
                'borderStyle': 'dashed',
                'borderRadius': '5px',
                'textAlign': 'center',
                'margin': '10px'
            },
            multiple=False
        ),
        html.Div(id="uploaded-details-div")
    ])

def output_div() -> html.Div:
    return dcc.Loading(
        html.Div(id="nlp-output-div", className="py-5"),
        type="circle")

def layout():
    return html.Div([
            input_div(),
            output_div()
        ])



@callback(
    Output("uploaded-details-div", "children"),
    Input("upload-file", "contents"),
    State("upload-file", "filename"),
    State("upload-file", "last_modified")
)
def update_uploaded_details(file_content, file_name, modified_date):
    """
    Display metadata for an uploaded file.

    Validates the uploaded file type and shows basic information
    about supported PDF uploads.

    Args:
        file_content (str | None): Uploaded file contents.
        file_name (str | None): Uploaded file name.
        modified_date (int | None): File modification timestamp.

    Returns:
        Component | None: Upload details or an error message.
    """

    if file_content:

        file_type = Path(file_name).suffix

        if file_type in [".pdf"]:

            return html.Div([
                        html.H3("Uploaded File"),
                        html.H5(file_name),
                        html.P(f"Last updated: {datetime.fromtimestamp(modified_date)}"),
                    ], style={"margin": "10px"})

        else:
            return html.P(f"Unsupported file type: {file_type}")
    else:
        return None


@callback(
    Output("nlp-output-div", "children"),
    Input("submit-button", "n_clicks"),
    State("input-type-tabs", "value"),
    State("custom-text-textarea", "value"),
    State("upload-file", "contents"),
)
def handle_sumbit_query(n_clicks, input_type, text, file_content):
    """
    Process user-submitted text or PDF content for NLP analysis.

    Text input is cleaned and analyzed directly, while uploaded PDFs
    are processed through GROBID to extract content before running
    the NLP pipeline.

    Args:
        n_clicks (int): Submit button click count.
        input_type (str): Selected input mode.
        text (str | None): User-provided text.
        file_content (str | None): Base64-encoded uploaded file.

    Returns:
        Component: NLP results, validation messages, or error output.
    """


    if not n_clicks or not text and file_content is None:
        print("No entry")
        return html.P("No text entered or file uploaded")

    # Clean string
    try:
        if input_type == "text-tab":
            text = remove_html_tags(text)
            text = clean_string(text)

            return get_labelled_sentences_layout(text, is_str=True)
        else:
            # Decode content to base64
            _, content_string = file_content.split(",")
            decoded_bytes = base64.b64decode(content_string)

            # Save decoded bytes into BytesIO
            content = io.BytesIO(decoded_bytes)

            name, status, tei = grobid_client.process_documents('processFulltextDocument', [content])[0]
            print("status", status)
            extracted = GrobidExtractor().extract(tei)

            if status == 200:

                return get_labelled_sentences_layout(extracted)
            else:
                return [html.H3("Grobid Error"), du.status_alert(f"Unexpected Error from Grobid Extractor: {status}", False), html.P(status)]
    except Exception as e:
        return [html.H3("Error"), du.status_alert(f"Unexpected Error: {e.__str__()}", False), html.P(extracted.__str__())]



def get_labelled_sentences_layout(text, is_str = False):
    """
    Generate a presentable NLP analysis view.

    Processes text through the NER pipeline, extracts named entity
    spans for each sentence, and renders annotated sentences using
    the presentable NLP component.

    Args:
        text (str): Input text or extracted document content.
        is_str (bool, optional): Indicates whether the input is raw
            text rather than a preprocessed extraction result.
            Defaults to False.

    Returns:
        html.Div: NLP analysis summary and annotated sentence list.
    """


    start = time.time()
    utc_start = datetime.now(timezone.utc)
    utc_start = utc_start.strftime("%Y-%m-%d at %H:%M:%S UTC")

    if is_str:
        text_article = Article(title="", abstract=text, meta={"id": 1})
        sentences = ner_transformer.prep_sentences(text_article)
    else:
        data = ner_transformer.transform(d=text)
        sentences = data.get("sentences")

    presentable_rows = []

    for sentence in tqdm(sentences, desc="Processing sentences"):
        spans = transformer.prep_ner_spans(sentence)

        presentable_rows.append(presentable_nlp(spans, sentence))

    end = time.time()
    runtime = end - start

    return html.Div([html.H3("NLP Analysis"), du.status_alert(f"{len(sentences)} sentences processed in {runtime:.3f} seconds on {utc_start}"), *presentable_rows])
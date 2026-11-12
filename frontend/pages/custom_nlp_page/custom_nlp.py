from datetime import datetime

import dash
import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dcc, html
from tqdm import tqdm

from common.utilities import clean_string, remove_html_tags
from db.models import Article
from frontend.components import presentable_nlp
from pipeline.implementation import MultiTransformer, NERTransformer

dash.register_page(__name__, path="/custom")

transformer = MultiTransformer()
ner_transformer = NERTransformer()

def input_div() -> html.Div:
    return html.Div([
        html.H3("Custom Text"), 
        html.Div(dcc.Tabs(id="input-type-tabs", value="text-tab", children=[
                    dcc.Tab(label="Text", value="text-tab", children=text_input_div()),
                    dcc.Tab(label="Upload document", value="upload-tab", children=upload_input_div())
                ]), className="p-2", style={
                    "height": "500px",
                    "display": "flex",
                    "flexDirection": "column"
                }),
        dbc.Button("Submit", color="primary", className="me-1 w-100", id="submit-button", style={
            "height": "40px"
        })
    ], className="mb-10 p-2")


def text_input_div() -> html.Div:
    return html.Div([
        dcc.Textarea(id="custom-text-textarea", 
                    placeholder="Type your text here", style={
                    "flex": 1,
                    "width": "100%",
                    "padding": "12px",
                    "resize": "vertical",
                },), 
    ])

def upload_input_div() -> html.Div:
    return html.Div([
        html.A("Upload a pdf, docx, or txt"),
        dcc.Upload(
            id="upload-file", 
            children=html.Div([
                "Drag and Drop or ", html.A("Select File")
            ]), 
            style={
                "width": "100%", 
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
        html.Div(id="nlp-output-div", className="py-5 px-2"), 
        type="circle")

def layout():
     return dbc.Container(
        [
            dbc.Row([
                input_div(),
                output_div()
            ]
                
            ),
        ],
    )


@callback(
    Output("uploaded-details-div", "children"),
    Input("upload-file", "contents"), 
    State("upload-file", "filename"), 
    State("upload-file", "last_modified")
)
def update_uploaded_details(file_content, file_name, modified_date):
    if file_content:
        return html.Div([
            html.H5(file_name), 
            html.A(f"Last updated: {datetime.fromtimestamp(modified_date)}"), 
            html.Span(file_content)
        ], className="p-1")
    else:
        return None


@callback(
    Output("nlp-output-div", "children"), 
    Input("submit-button", "n_clicks"), 
    State("input-type-tabs", "value"),
    State("custom-text-textarea", "value"),
    State("upload-file", "contents"), 
)
def handle_sumbit_query(n_clicks, input_type, text, file): 

    if not n_clicks or not text: 
        return

    # Clean string 
    if input_type == "text-tab":
        text = remove_html_tags(text)
        text = clean_string(text)

        text_article = Article(title="", abstract=text, meta={"id": 1})
    else: 
        return html.Span(file)

    sentences = ner_transformer.prep_sentences(text_article)

    presentable_rows = []
    for sentence in tqdm(sentences, desc="Processing sentences"):
        try:
            spans = transformer.prep_ner_spans(sentence)
        except Exception as e: 
            print(e)

        presentable_rows.append(presentable_nlp(spans, sentence))

    return html.Div([html.H3("NLP Analysis"), dbc.Row(presentable_rows)])
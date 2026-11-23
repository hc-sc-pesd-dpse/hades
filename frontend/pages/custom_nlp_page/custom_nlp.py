from datetime import datetime

import base64
from bs4 import BeautifulSoup
import dash
import dash_bootstrap_components as dbc
from dash import Input, Output, State, callback, dcc, html
import io
from tqdm import tqdm
from pathlib import Path
from grobid_client.grobid_client import GrobidClient

from common.utilities import clean_string, remove_html_tags
from db.models import Article
from frontend.components import presentable_nlp
from pipeline.implementation import GrobidExtractor, MultiTransformer, NERTransformer, GenericNERTransformer

dash.register_page(__name__, path="/custom")

transformer = MultiTransformer()
ner_transformer = NERTransformer()
grobid_client = GrobidClient(grobid_server="http://localhost:8070")

def input_div() -> html.Div:
    return html.Div([
        html.H3("Custom Input"),
        html.Span("Provide text or upload an article in PDF format"), 
        html.Div(dcc.Tabs(id="input-type-tabs", value="text-tab", children=[
                    dcc.Tab(label="Text", value="text-tab", children=text_input_div()),
                    dcc.Tab(label="Upload PDF", value="upload-tab", children=upload_input_div())
                ]), className="p-2 mt-3", style={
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
                "Drag and Drop or ", html.A("Select File")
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


    if not n_clicks or not text and file_content is None: 
        print("No entry")
        return html.P("No text entered or file uploaded")

    # Clean string 
    if input_type == "text-tab":
        text = remove_html_tags(text)
        text = clean_string(text)

        text_article = Article(title="", abstract=text, meta={"id": 1})
        sentences = ner_transformer.prep_sentences(text_article)
    else: 
        try:
            # Decode content to base64
            _, content_string = file_content.split(",")
            decoded_bytes = base64.b64decode(content_string)

            # Save decoded bytes into BytesIO
            content = io.BytesIO(decoded_bytes)
            
            name, status, tei = grobid_client.process_documents('processFulltextDocument', [content])[0]
            print("status", status)
            extracted = GrobidExtractor().extract(tei)

            if status == 200:

                print(extracted)

                data = GenericNERTransformer().transform(d=extracted)

                sentences = data.get("sentences")

                presentable_rows = []
                
                for sentence in tqdm(sentences, desc="Processing sentences"):
                    try:
                        spans = transformer.prep_ner_spans(sentence)
                    except Exception as e: 
                        print(e.__str__())

                    presentable_rows.append(presentable_nlp(spans, sentence))

                return html.Div([html.H3("NLP Analysis"), *presentable_rows])
            else:
                return [html.H3("Grobid Error"), html.P(status)]
        except Exception as e:
            return [html.H3("Error"), html.P(e.__str__()), html.P(extracted.__str__())]

    


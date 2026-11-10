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
        dcc.Textarea(id="custom-text-textarea", 
                        placeholder="Type your text here", style={
                        "width": "100%",
                        "height": "500px",
                        "padding": "12px",
                        "resize": "vertical",
                    },), 
        dbc.Button("Submit", color="primary", className="me-1 w-100", id="submit-button", style={
            "height": "40px"
        })
    ], className="mb-10 p-2")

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
    Output("nlp-output-div", "children"), 
    Input("submit-button", "n_clicks"), 
    State("custom-text-textarea", "value"),
)
def handle_sumbit_query(n_clicks, text): 

    if not n_clicks or not text: 
        return

    # Clean string 
    text = remove_html_tags(text)
    text = clean_string(text)

    text_article = Article(title="", abstract=text, meta={"id": 1})
    sentences = ner_transformer.prep_sentences(text_article)

    presentable_rows = []
    for sentence in tqdm(sentences, desc="Processing sentences"):
        try:
            spans = transformer.prep_ner_spans(sentence)
        except Exception as e: 
            print(e)

        presentable_rows.append(presentable_nlp(spans, sentence))

    return html.Div([html.H3("NLP Analysis"), dbc.Row(presentable_rows)])
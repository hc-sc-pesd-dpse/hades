import dash
from dash import html, dcc, callback, Input, Output, State
import dash_bootstrap_components as dbc 
from frontend.components import presentable_nlp
from db.models import Article
from pipeline.implementation import MultiTransformer, NERTransformer
from tqdm import tqdm

dash.register_page(__name__, path="/custom")

transformer = MultiTransformer()
ner_transformer = NERTransformer()

def input_div() -> html.Div:
    return html.Div(
        dbc.Row([
            html.H3("Custom Text"), 
            dcc.Textarea(id="custom-text-textarea", 
                         placeholder="Type your text here", style={
                            "width": "100%",
                            "height": "500px",
                            "padding": "12px",
                            "resize": "vertical",
                        },), 
            dbc.Button("Submit", color="primary", className="me=1", id="submit-button")
        ])
    , className="mb-4")

def output_div() -> html.Div:
    return html.Div([
        html.H3("NLP Output"),
        dcc.Loading(html.Div(id="nlp-output-div"), type="circle")
    ])

def layout():
     return dbc.Container(
        [
            html.H1(
                "Custom NLP Analyzer",
                className="text-center my-4"
            ),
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

    text_article = Article(title="", abstract=text, meta={"id": 1})
    sentences = ner_transformer.prep_sentences(text_article)

    presentable_rows = []
    for sentence in tqdm(sentences, desc="Processing sentences"):
        try:
            spans = transformer.prep_spans(sentence)
        except Exception as e: 
            print(e)

        presentable_rows.append(presentable_nlp(spans, sentence))

    return dbc.Row(presentable_rows)
import dash
import dash_bootstrap_components as dbc
import pandas as pd
from dash import Input, Output, State, callback, dcc, html

from db import queries
from db.models import Article, ArticleIdentifier
from frontend.app_settings import BASE_URL
from frontend.components import data_table, query_form, substance_summary
from frontend.components.general.custom_components import heading
from frontend.pages.home_page import substance_info_card
from frontend.utils import image

TEMP_TABLE = pd.DataFrame([
    {"id": 1, "relevance":0.68, "PMID": 234420, "DOI": "12343.124", "Year": 2010, "Journal": "Andrologia", "Abstract": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Nam libero tortor, consectetur at cursus in, gravida sed massa. Quisque bibendum velit et quam eleifend, et volutpat diam vestibulum. Sed nec tincidunt dui. Praesent efficitur scelerisque volutpat. Suspendisse eu turpis a urna rhoncus tempus. Nunc sit amet massa faucibus, facilisis ex id, faucibus velit. Integer lobortis turpis ut neque tempus, eu commodo arcu tempus. In semper aliquam venenatis. Duis molestie elit id faucibus ultrices."},
    {"id": 2, "relevance":0.63, "PMID": 232344, "DOI": "12343.124", "Year": 2015, "Journal": "Nature", "Abstract": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Nam libero tortor, consectetur at cursus in, gravida sed massa. Quisque bibendum velit et quam eleifend, et volutpat diam vestibulum. Sed nec tincidunt dui. Praesent efficitur scelerisque volutpat. Suspendisse eu turpis a urna rhoncus tempus. Nunc sit amet massa faucibus, facilisis ex id, faucibus velit. Integer lobortis turpis ut neque tempus, eu commodo arcu tempus. In semper aliquam venenatis. Duis molestie elit id faucibus ultrices."},
    {"id": 3, "relevance":0.23, "PMID": 235254, "DOI": "12343.124", "Year": 2009, "Journal": "Andrologia", "Abstract": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Nam libero tortor, consectetur at cursus in, gravida sed massa. Quisque bibendum velit et quam eleifend, et volutpat diam vestibulum. Sed nec tincidunt dui. Praesent efficitur scelerisque volutpat. Suspendisse eu turpis a urna rhoncus tempus. Nunc sit amet massa faucibus, facilisis ex id, faucibus velit. Integer lobortis turpis ut neque tempus, eu commodo arcu tempus. In semper aliquam venenatis. Duis molestie elit id faucibus ultrices."},
    {"id": 4, "relevance":0.5, "PMID": 654543, "DOI": "12343.124", "Year": 2025, "Journal": "Andrologia", "Abstract": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Nam libero tortor, consectetur at cursus in, gravida sed massa. Quisque bibendum velit et quam eleifend, et volutpat diam vestibulum. Sed nec tincidunt dui. Praesent efficitur scelerisque volutpat. Suspendisse eu turpis a urna rhoncus tempus. Nunc sit amet massa faucibus, facilisis ex id, faucibus velit. Integer lobortis turpis ut neque tempus, eu commodo arcu tempus. In semper aliquam venenatis. Duis molestie elit id faucibus ultrices."},
    {"id": 5, "relevance":0.12, "PMID": 564565, "DOI": "12343.124", "Year": 2018, "Journal": "Andrologia", "Abstract": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Nam libero tortor, consectetur at cursus in, gravida sed massa. Quisque bibendum velit et quam eleifend, et volutpat diam vestibulum. Sed nec tincidunt dui. Praesent efficitur scelerisque volutpat. Suspendisse eu turpis a urna rhoncus tempus. Nunc sit amet massa faucibus, facilisis ex id, faucibus velit. Integer lobortis turpis ut neque tempus, eu commodo arcu tempus. In semper aliquam venenatis. Duis molestie elit id faucibus ultrices."},
    {"id": 6, "relevance":0.84, "PMID": 457343, "DOI": "12343.124", "Year": 2010, "Journal": "Andrologia", "Abstract": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Nam libero tortor, consectetur at cursus in, gravida sed massa. Quisque bibendum velit et quam eleifend, et volutpat diam vestibulum. Sed nec tincidunt dui. Praesent efficitur scelerisque volutpat. Suspendisse eu turpis a urna rhoncus tempus. Nunc sit amet massa faucibus, facilisis ex id, faucibus velit. Integer lobortis turpis ut neque tempus, eu commodo arcu tempus. In semper aliquam venenatis. Duis molestie elit id faucibus ultrices."},
    {"id": 7, "relevance":0.123, "PMID": 473453, "DOI": "12343.124", "Year": 2019, "Journal": "Andrologia", "Abstract": "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Nam libero tortor, consectetur at cursus in, gravida sed massa. Quisque bibendum velit et quam eleifend, et volutpat diam vestibulum. Sed nec tincidunt dui. Praesent efficitur scelerisque volutpat. Suspendisse eu turpis a urna rhoncus tempus. Nunc sit amet massa faucibus, facilisis ex id, faucibus velit. Integer lobortis turpis ut neque tempus, eu commodo arcu tempus. In semper aliquam venenatis. Duis molestie elit id faucibus ultrices."},
])
COLUMNS = ["id", 'relevance', 'PMID', 'DOI', 'Year', 'Journal', 'Abstract']


def get_related_documents(casrn: str) -> list[Article]:
    substance = queries.get_substance_and_documents(casrn)
    if not substance:
        return []
    
    documents = substance.documents

    related_documents = []

    for document in documents:
        identifiers = document.identifiers

        related_documents.append(
            {
                "id": document.id, 
                "title": f"[{document.title}]({BASE_URL}document/{document.id})", 
                "journal": document.journal, 
                "year": document.year, 
                "identifiers": get_external_links(identifiers)
            }
        )
    return pd.DataFrame(related_documents)


dash.register_page(
    __name__, 
    path="/"
)

            
def get_external_links(identifiers: list[ArticleIdentifier]):
    buttons = []
    for id in identifiers:
        if id.identifier_type == "doi":
            buttons.append(
                f"[DOI](https://doi.org/{id.identifier})"
            )
        elif id.identifier_type == "pmid":
            buttons.append(
                f"[PMID](https://pubmed.ncbi.nlm.nih.gov/{id.identifier})"
            )
    return "\n".join(buttons)


def article_table():
    header = heading("Related Articles")
    table_div = dcc.Loading(
        children=html.Div(id="document-table-div", style={"minHeight": "200px"}), 
        type="graph", 
    )
    return html.Div([header, table_div])
    


def layout():
    return html.Div([
        dbc.Row([
            dbc.Col(query_form, className="col-4"), 
            dbc.Col(substance_info_card, className="col-8")
        ], className="g-10"),
        substance_summary,
        article_table(), 
    ])


@callback(
    Output('substance-image', 'src', allow_duplicate=True),
    Output('substance-image-menu', 'options'),
    Output('substance-image-menu', 'value'),
    Output('document-table-div', 'children'),
    Input('casrn-input', 'value'),
    prevent_initial_call=True
)
def update_substance_info(casrn: str):
    print("Casrn", casrn)
    
    options = image.get_image_options(casrn)
    if options:
        image_path = image.get_image_path(casrn, options[0])
        value = options[0]
        print("image_path", image.get_image_path(casrn, options[0]))
        print("actual graph", dash.get_asset_url(image_path))

        data = get_related_documents(casrn)

        columns = ["id", "title", "year", "journal", "identifiers"]
        doc_table = data_table(data, columns, presentation={"title": "markdown", "identifiers": "markdown"}, id="document-table", sort_column_id="id")

        return dash.get_asset_url(image_path), options, value, doc_table

    return None, [], None, None

@callback(
    Output('substance-image', 'src', allow_duplicate=True),
    State('casrn-input', 'value'),
    Input('substance-image-menu', 'value'),
    prevent_initial_call=True
)
def update_substance_image(casrn: str, option: str):
    image_path = image.get_image_path(casrn, option)
    return dash.get_asset_url(image_path)


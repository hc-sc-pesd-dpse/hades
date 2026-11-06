import dash_bootstrap_components as dbc
from dash import Dash, html, page_container

from frontend.app_settings import BASE_URL
from frontend.components import navbar, footer

app = Dash(name=__name__,
           title="HADES: Health Canada Automated Data Extraction System",
           external_stylesheets=[dbc.themes.FLATLY, dbc.icons.FONT_AWESOME],
           #prevent_initial_callbacks=True,
           #suppress_callback_exceptions=True,
           use_pages=True,
           url_base_pathname=BASE_URL, 
           assets_folder="../assets",
           meta_tags=[{'name': 'robots', 'content': 'noindex'}] # Disallow indexing by crawlers
           )

def serve_layout() -> html.Div:
    '''The layout of the application'''
    return html.Div(
        [
            navbar, 
            dbc.Container(
                page_container, 
                className="my-2"
            ), 
            footer
        ]
    )

app.layout = serve_layout

if __name__ == "__main__":
    app.run(port=8050, debug=False)
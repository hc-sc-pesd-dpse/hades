import dash_bootstrap_components as dbc
from dash import Dash, Input, Output, callback, html, page_container

from common import config
from frontend.components import footer, info_modals, navbar

app = Dash(name=__name__,
           title="HADES: Health Canada Automated Data Extraction System",
           external_stylesheets=[dbc.themes.FLATLY, dbc.icons.FONT_AWESOME, dbc.icons.BOOTSTRAP],
           #prevent_initial_callbacks=True,
           #suppress_callback_exceptions=True,
           use_pages=True,
           url_base_pathname=config.DASH_BASE_URL,
           assets_folder="../assets",
           meta_tags=[{'name': 'robots', 'content': 'noindex'}] # Disallow indexing by crawlers
           )

def serve_layout() -> html.Div:
    '''The layout of the application'''
    return html.Div(
        [
            navbar,
            dbc.Container([
                info_modals.help_modal,
                info_modals.about_modal,
                info_modals.stats_modal,
                info_modals.feedback_modal,
                page_container,
            ], className="py-2 px-3"),
            footer
        ]
    )


@callback(
    Output('help-modal', 'is_open'),
    Input('help-link', 'n_clicks'),
)
def show_help_modal(n_clicks):
    if n_clicks: return True


@callback(
    Output('about-modal', 'is_open'),
    Input('about-link', 'n_clicks')
)
def show_about_modal(n_clicks):
    if n_clicks: return True


@callback(
    Output('stats-modal', 'is_open'),
    Input('stats-link', 'n_clicks')
)
def show_stats_modal(n_clicks):
    if n_clicks: return True


@callback(
    Output('feedback-modal', 'is_open'),
    Input('feedback-link', 'n_clicks')
)
def show_feedback_modal(n_clicks):
    if n_clicks: return True


app.layout = serve_layout


if __name__ == "__main__":
    app.run(port=config.DASH_PORT, debug=config.DASH_DEBUG)

import dash_bootstrap_components as dbc
from dash import html

footer = html.Footer([
    dbc.Col(
        html.P([
            html.I(className="fa-brands fa-canadian-maple-leaf m-1"), 
            html.Span("2026 ESRAB, SED, HECSB, Health Canada")
        ], className="mb-0 text-muted")
        , width=6
    ), 
    dbc.Col([
        html.A(
            html.Img(src="assets/hc_logo_en_fr.svg", height="30px", className="px-3"), 
            href="https://www.canada.ca/en/health-canada.html")
    ], width=6, className="d-flex justify-content-end")
], className="d-flex flex-wrap justify-content-between align-items-center py-3 my-4 border-top mt-auto")
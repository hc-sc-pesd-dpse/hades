import dash_bootstrap_components as dbc
from dash import dcc, html

from frontend.components.general.custom_components import (
    description_list,
    heading,
    standard_list,
)

substance_image_row = html.Div(
    [
        dbc.CardImg( top=True,  className='px-2 pt-2', id='substance-image'),
        dcc.Dropdown(
            id="substance-image-menu",
            multi=False,
            clearable=False,
            searchable=False
        )
    ], id="substance-info-div")

inventories = ["dummy"]
d = {
    'GC Inventories': inventories
}

substance_info_accordion = dbc.Row([
    dbc.Accordion([
        dbc.AccordionItem(id="inventory-accordion",
                        item_id="inventory-accordion",
                        title="GC Inventories"),
        dbc.AccordionItem(id="names-accordion",
                          item_id="names-accordion",
                          title="Names"),
        dbc.AccordionItem(id="structure-accordion",
                          item_id="structure-accordion",
                          title="Structure"),
        dbc.AccordionItem(id="cmp-status-accordion",
                          item_id="cmp-status-accordion",
                          title="CMP Status")
    ], id="substance-info-accordion")
])

substance_info_card = html.Div([
    heading("Substance Info", "substance-info-heading"),
    dbc.Card(
    [
        dbc.CardBody([
            dbc.Row([
                dbc.Col(substance_image_row, width=3),
                dbc.Col(substance_info_accordion, width=9)
            ])
        ])
    ])
], className="m-3")

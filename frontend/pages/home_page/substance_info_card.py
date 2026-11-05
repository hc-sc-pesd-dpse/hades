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
    ])

inventories = ["dummy"]
d = {
    'GC Inventories': inventories
}
name_count = 1
substance_info_accordion = dbc.Row([
    dbc.Accordion([
        dbc.AccordionItem(id="names-accordion", 
                          item_id="names-accordion", 
                          title="Names"),
        dbc.AccordionItem(id="general-info-accordion", 
                          item_id="general-info-accordion", 
                          title="General Info")
    ], id="substance-info-accordion")
])

substance_info_card = dbc.Row([
    dbc.Col(heading("Substance Info")),
    dbc.Card(
    [
        dbc.CardBody([
            dbc.Row([
                dbc.Col(substance_image_row, width=3),
                dbc.Col(substance_info_accordion, width=9)
            ])
        ])
    ], className="mb-3")
])

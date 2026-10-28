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
substance_info_accorion = dbc.Row([
    dbc.Accordion([
        dbc.AccordionItem(standard_list(inventories), title=f"GC Inventories ({len(inventories)})"), 
        dbc.AccordionItem(description_list(d), title=f"Names ({name_count})")
    ], start_collapsed=False)
])

substance_info_card = dbc.Row([
    dbc.Col(heading("Substance Info")),
    dbc.Card(
    [
        dbc.CardBody([
            dbc.Row([
                dbc.Col(substance_image_row, width=3),
                dbc.Col(substance_info_accorion, width=9)
            ])
        ])
    ], className="mb-3")
])

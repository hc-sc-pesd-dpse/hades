import dash_bootstrap_components as dbc
from dash import html

from frontend.app_settings import BASE_URL

navbar = dbc.NavbarSimple(
    [
        dbc.NavItem(dbc.NavLink(
            [
                html.I(className='fa-solid fa-fw fa-pen m-1'),
                'Custom'
            ], 
        id="custom-link", href=f"{BASE_URL}custom")),
        dbc.NavItem(dbc.NavLink(
            [
                html.I(className='fa-solid fa-fw fa-circle-question m-1'),
                'Help'
            ],
        id="help-link")),

        dbc.NavItem(dbc.NavLink(
            [
                html.I(className='fa-solid fa-fw fa-circle-info m-1'),
                'About'
            ], 
        id="about-link")), 

        dbc.NavItem(dbc.NavLink(
            [
                html.I(className='fa-solid fa-fw fa-chart-simple m-1'),
                'Stats'
            ], 
        id="stats-link")), 

        dbc.NavItem(dbc.NavLink(
            [
                html.I(className='fa-solid fa-fw fa-comment m-1'),
                'Provide Feedback'
            ], 
        id="feedback-link")), 
    ], 
    brand="HADES: Health Canada Automated Data Extraction System", 
    brand_href=BASE_URL, 
    color="primary", 
    dark=True, 
    fluid=True, 
    links_left=False
)
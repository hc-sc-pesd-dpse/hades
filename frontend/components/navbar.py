import dash_bootstrap_components as dbc
from dash import html

from frontend.app_settings import BASE_URL

navbar = dbc.NavbarSimple(
    [
        dbc.NavItem(dbc.NavLink(
            [
                html.I(className='fa-solid fa-fw fa-circle-user'),
                'Custom'
            ], 
        id="custom-link", href=f"{BASE_URL}custom")),
        dbc.NavItem(dbc.NavLink(
            [
                html.I(className='fa-solid fa-fw fa-circle-question'),
                'Help'
            ],
        id="help-link", href="#")), 

        dbc.NavItem(dbc.NavLink(
            [
                html.I(className='fa-solid fa-fw fa-circle-info'),
                'About'
            ], 
        id="about-link", href="#")), 

        dbc.NavItem(dbc.NavLink(
            [
                html.I(className='fa-solid fa-fw fa-chart-simple'),
                'Stats'
            ], 
        id="stats-link", href="#")), 

        dbc.NavItem(dbc.NavLink(
            [
                html.I(className='fa-solid fa-fw fa-comment'),
                'Provide Feedback'
            ], 
        id="feedback-link", href="#")), 
    ], 
    brand="HADES: Health Canada Automated Literature Screener", 
    brand_href=BASE_URL, 
    color="primary", 
    dark=True, 
    fluid=True, 
    links_left=False
)
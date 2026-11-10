import dash_bootstrap_components as dbc

help_modal = dbc.Modal(
    [
        dbc.ModalHeader("Help"), 
        dbc.ModalBody("help")
    ], 
    id="help-modal", is_open=False)


about_modal = dbc.Modal(
    [
        dbc.ModalHeader("About"), 
        dbc.ModalBody("about")
    ], 
    id="about-modal", is_open=False)


stats_modal = dbc.Modal( 
    [
        dbc.ModalHeader("Stats"), 
        dbc.ModalBody("stats")
    ], 
    id="stats-modal", is_open=False)


feedback_modal = dbc.Modal( [
        dbc.ModalHeader("Provide Feedback"), 
        dbc.ModalBody("feedback")
    ], 
    id="feedback-modal", is_open=False)



# Frontend
## File hierarchy 
Model-View-Presenter (MVC) Design pattern
Model: handling data and business logic
View: Presenting the UI
Presenter: Get data from model, structuring and updating the views

/services (Model)
- Intermediate layer between frontend and backend/database
- Transforming backend data into business logic 
- Endpoint of frontend retrieving data from backend/database 

/frontend
app.py (configuration of the dash engine)
run.sh (server start up commands)

/frontend/pages/* (Presenter)
- Layout and callbacks of each page

/frontend/components/* (View)
- UI components, containing the UI layout only


# To be implemented/fixed 
- CASRN filtering's select all checkbox 
- Related CASRN graph
- Substance info
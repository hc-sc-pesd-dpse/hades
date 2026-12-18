# HADES Frontend 
Web app that allows user to search and retrieve statistics of the article data retrieved by HADES's ETL & NLP pipeline. 


# Description 
A frontend built with Dash and Plotly to enable user search, view statistics and download articles related to a CASRN or topics. 
- Search articles by CASRN or full text search 
- Filters by publication year and NER labels 
- Displays substance information (i.e. inventories, names, structures and CMP status)
- Displays related article statistics of publication year, NLP labels occurrence and co-occurence frequencies
- Upload PDF or text to perform NLP labelling 
- View individual article's abstract with NLP labelling
- Export the list of articles into JSON or xlsx


# Setup 
1. Ensure config.toml is set up as described in the general README 
2. Ensure python virtual environment is created & activated and required packages are installed as described in the general README

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Ensure the following services are up and running 
    - ElasticSearch 
    - GROBID 
    - Substance Inventory API 

3. Start the Dash server 
```bash
frontend/run.bash
```


# Testing 
Frontend includes unit testing by Selenium and pytest (In development). It can perform automated testing of the UI and its user interactions. 

Note: Some tasks could fail due to not enough wait time. Re-run the specific test to check if it's recurring or not. 

## File structure
Components
Designed to create reusable functions/actions for common dash core components or bootstrap components.
- To cast the component, first find the div with the id defined in Dash using findElementByID. Then, you may cast the WebElement as the component. 

Pages
Designed to locate elements on the page 

Tests
Unit tests and reusable interactions 


## Setup 
*Prerequisite: Follow the frontend setup steps to ensure all required services and packages already in place*
1. Ensure the Dash server is up and running
If haven't, you may start the server by the following command 
    ```bash 
    frontend/run.bash
    ```

2. Run pytest 
```bash 
pytest frontend/tests/tests/test_home_page.py
```


# Future Development and Possible Implementations

UI
- Loading animation after clicking download button and until the export file is ready 
- Remove NER barchart loading effect after clicking on one of its bar
- Switch publication year barchart clicking effect to follow a similar logic to flight ticket calendar 
    - First click: Select the start year 
    - Second click: Select the end year
    - Third click: If after the current start year, then update the end year, else reset the range and select as start year

CI/CD Pipeline
- Implement unit tests for home page's full-text search and article table 
- Utilize GitHub actions for automated CI/CD (run Selenium tests and publish to server)
    - Prerequisites
        - All local services API are hosted in deployment server and public are available to access. 



## File hierarchy 
/components - Reusable UI Components 
    /general - Customized common components (i.e. Heading, description list, dropdown)
/markdown - Text content of the info modals
/pages - Page layout, callbacks and page-specific components
/tests - Selenium-based unit tests for frontend interactions 
    /components - Object classes of the UI components and actions 
    /pages - Class that includes Selenium retrieval of components on the page 
    /tests - Unit tests of each page 
    /utils - ElasticSearch database queries for validation & custom errors

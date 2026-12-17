# HADES Backend

HADES: Health Canada Automated Data Extraction System

## Description

A modular extract-transform-load (ETL) pipeline for applying NLP to articles from HALS

- Employs dependency injection design pattern
- Modular, generic framework defined using abstract base classes
    - Extract, transform, and load steps are decoupled
- Implementations for extract, transform, and load steps
    - User can specify which implementations to use in `config.toml`
    - A few implementations are included
        - Extraction of data from jsonl
        - NLP transformation of text into structured data
        - File and database loaders to persist structured data
    - Users can write and register their own implementations
    - Includes mock implementations for testing and gathering isolated timing stats
- Logging functionality via mixin
- Manages services via `manage.py`
- Processes articles from HALS via `main.py`
- Perform bulk ETL via `bulk_etl.py`


Includes a web app that filter and visualize data.
- Users can find related articles through casrn and full-text search 
- Start server via `frontend/run.bash`

## Setup

Create python virtual environment and install requirements

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Define configuration in `config.toml` (see `example_config.toml`)

## Bulk ETL

- Initialize database
    - `python manage.py --init --commit`
- Populate databse with substance records
    - `python bulk_etl.py --substance_etl`
- Run NLP ETL pipeline on article data from HALS
    - `python bulk_etl.py --article_etl`

## Modules

- common
    - Utility functions
    - ETL run configuration
- db
    - Elasticsearch data model, queries, and operations
- frontend 
    - Dash web app that displays statistics and allow users to filter articles
    - Export filtered articles to xlsx and JSON
- mixins
    - Mixin design pattern used to add functionality to pipeline component classes, e.g. logging
- nlp
    - Loads existing NLP models, e.g. spacy en_core_web_lg, custom spacy NER model for hazard information extraction
- pipeline
    - Uses dependency injection/inversion design pattern
    - Framework and implementation of modular ETL pipeline
    - Includes mock classes for testing
    - Register pipeline and mixin components with class decorator `@register`
- services
    - In-memory look-up for pmid-casrn mapping

## Files

- bulk_etl.py
    - Run ETL pipeline using Elasticsearch bulk() load function - faster than standard ETL pipeline
- config.toml
    - Define ETL run configuration
    - Registered pipeline and mixin components to use in run can be specified by class name
- example_config.toml
    - Example configuration
- main.py
    - Run ETL pipeline
- manage.py
    - Manage elasticsearch index
- pyproject.toml
- requirements.txt
    - Python package requirements

## Directories

- logs
    - Log files
- venv
    - Python virtual environment

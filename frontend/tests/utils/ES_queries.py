from db import queries
from db.enums import SpanTypes

import pandas as pd


def get_related_documents_year_count(casrn: str):

    try: 
        query = queries.ArticleSearch().search().query("match", casrn=casrn)
        year_counts = queries.get_most_common(query, "year", order={"_key": "asc"})
        return year_counts
    except Exception as e:
        print(e)


def get_related_documents_ner_count(casrn: str):


    query = queries.ArticleSearch().search().query("match", casrn=casrn).query("match", doctype="article")
    
    document_ids = [doc.meta.id for doc in query.scan()]

    ner_counts = queries.get_spans_and_entity_counts(SpanTypes.NAMED_ENTITY, document_ids)
    results = []
    for index, ner in enumerate(ner_counts):
        results.append((ner[0].replace("_", " ").title(), ner[1]))
    return dict(results)




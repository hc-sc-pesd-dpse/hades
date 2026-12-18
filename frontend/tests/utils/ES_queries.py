from db import queries
from db import models
from db.enums import SpanTypes, Doctype, NERLabels

import pandas as pd


def get_related_documents_year_count(casrn: str):

    try: 
        query = queries.ArticleSearch().search().query("match", casrn=casrn)
        year_counts = queries.get_most_common(query, "year", order={"_key": "asc"})
        return year_counts
    except Exception as e:
        print(e)


def get_related_documents_ner_count(casrn: str):


    query = queries.ArticleSearch().search().query("match", casrn=casrn).query("match", doctype=Doctype.ARTICLE)
    
    document_ids = [doc.meta.id for doc in query.scan()]

    ner_counts = queries.get_spans_and_entity_counts(SpanTypes.NAMED_ENTITY, document_ids)
    results = []
    for index, ner in enumerate(ner_counts):
        results.append((ner[0].replace("_", " ").title(), ner[1]))
    return dict(results)


def get_casrn_related_articles(casrn: str):

    articles = models.Article().search().query("match", casrn=casrn).query("match", doctype=Doctype.ARTICLE).scan()

    return articles


def get_presentable_unique_span_types_of_related_articles(casrn: str):

    articles = get_casrn_related_articles(casrn)
    article_ids = [article.meta.id for article in articles]

    query = models.Span().search().query("terms", article_id=article_ids).query("match", doctype=Doctype.SPAN).exclude("terms", label=["SUBJECT", "VERB", "OBJECT"])

    span_types = queries.get_unique_items(query, "label")
    present_span_types = [x.replace("_", " ").title() for x in span_types]

    return present_span_types


def get_casrn_related_articles_span_stats(casrn: str, ner_label: NERLabels):

    articles = get_casrn_related_articles(casrn)
    article_ids = [article.meta.id for article in articles]

    span_counts = queries.get_normalized_text_counts(article_ids, SpanTypes.NAMED_ENTITY, ner_label)
    return span_counts
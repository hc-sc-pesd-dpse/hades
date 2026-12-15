from elasticsearch.dsl import A, FacetedSearch, Q, TermsFacet
from elasticsearch.dsl.response import Response

from common import config
from db.enums import Doctype, NERLabels, SpanTypes, SVOLabels
from db.models import Article, ArticleIdentifier, Sentence, Span


class ArticleSearch(FacetedSearch):

    index = config.ES_INDEX_NAME
    doc_types = [Article]
    fields =['casrn', 'title', 'abstract', 'journal', 'first_author']

    facets = {
        'casrn': TermsFacet(field='casrn'),
        'first_author': TermsFacet(field='first_author.keyword'),
        'journal': TermsFacet(field='journal.keyword'),
        'year': TermsFacet(field='year'),
    }

    def search(self):
        # Add filter by doctype.
        s = super().search()
        return s.filter('term', doctype=Doctype.ARTICLE)


class ArticleIdentifierSearch(FacetedSearch):

    index = config.ES_INDEX_NAME
    doc_types = [ArticleIdentifier]
    fields = ['article_id', 'doctype', 'identifier']

    facets = {
        'article_id': TermsFacet(field='article_id'),
        'doctype': TermsFacet(field='doctype'), 
        'identifier': TermsFacet(field='identifier')
    }

    def search(self):
        s = super().search()
        return s.filter('term', doctype=Doctype.ARTICLE_IDENTIFIER)

    
class SentenceSearch(FacetedSearch):

    index = config.ES_INDEX_NAME
    doc_types = [Sentence]
    fields = ['text', 'article_id']

    facets = {
        'article_id': TermsFacet(field='article_id'),
        'text': TermsFacet(fields="text")
    }

    def search(self):
        s = super().search()
        return s.filter('term', doctype=Doctype.SENTENCE)


class SpanSearch(FacetedSearch):
    index = config.ES_INDEX_NAME
    doc_types = [Span]
    fields = ['normalized_text', 'article_id', 'sentence_id', 'label', '_type']

    facets = {
        'normalized_text': TermsFacet(field='normalized_text'), 
    }

    def search(self):
        s = super().search()
        return s.filter('term', doctype=Doctype.SPAN)


def get_span_label_counts(article_id:list[str], size:int=25) -> dict:
    '''Get NER and SVO span label counts.'''
    a = A('terms', field='label', size=size)
    s = (
        Span.search()
        .query('match', doctype=Doctype.SPAN)
        .query('terms', article_id=article_id)
    )
    s.aggs.bucket('label_terms', a)
    r = s.execute()
    print(r.took)
    return [(y['key'], y['doc_count']) for y in r.aggs['label_terms'].buckets]

def get_most_common(search, field:str, size:int=100, order=None) -> list:
    '''Get most common values for given search query and field.'''
    a = A('terms', 
          field=field, 
          size=size, 
          order=order if order else {"_count": "desc"}
        )
    s = search.query('exists', field=field)
    s.aggs.bucket('top_terms', a)
    r = s.execute()
    return {x.key: x.doc_count for x in r.aggs.top_terms.buckets}

    
def get_cardinality(cls, field:str) -> int:
    '''Get count of distinct values for given cls and field.'''
    a = A('cardinality', field=field)
    s = cls.search().query('exists', field=field)
    s.aggs.bucket('count', a)
    r = s.execute()
    return r.aggs.count.value


def get_unique_items(cls, field: str) -> list[str]:
    '''Get the unique values of a keyword column from the results of a query'''
    a = A(
          "terms",
          field=field,
          order={"_key": "asc"}, 
          size=50
          )
    s = cls.query('exists', field=field)
    s.aggs.bucket("unique_labels", a)

    r = s.execute()
    return [x.key for x in r.aggs.unique_labels.buckets]


def get_entity_counts_slow(labels:NERLabels|SVOLabels, article_id:list[str], field:str='normalized_text', size:int=10) -> tuple[dict, float]:
    '''
    Get entity counts for given labels, field, and article ids.
    Looping over labels is slow.
    '''
    d = {}
    elapsed_ms = 0
    for x in labels:
        a = A('terms', field=field, size=size)
        s = (
            Span.search()
            .query('match', doctype=Doctype.SPAN)
            .query('match', label=x)
            .query('terms', article_id=article_id)
        )
        s.aggs.bucket('label_terms', a)
        r = s.execute()
        elapsed_ms += r.took
        d[x.value] = [(y['key'], y['doc_count']) for y in r.aggs['label_terms'].buckets]
    return d, elapsed_ms

def get_spans_and_entity_counts(type_:SpanTypes, article_id:str, field:str='normalized_text', size:int=20) -> Response:
    '''
    Get entity counts for given type_, field, and one or more article_id in a list.
    Using a nested aggregation is > 10x faster than get_entity_counts_slow()
    '''
    label_agg = A('terms', field='label', size=size)
    sub_field_agg = A('terms', field=field)
    s = (
        Span.search()
        .query('match', doctype=Doctype.SPAN)
        .query('match', type_=type_)
        .query('term', article_id=article_id)
    )
    s.aggs.bucket('label', label_agg).bucket(field, sub_field_agg)
    r = s.execute()
    return [(y['key'], y['doc_count']) for y in r.aggs['label'].buckets]

def get_normalized_text_counts(article_id: str | list[str], span_type: SpanTypes, ner_labels: NERLabels | list[NERLabels]) -> list:
    '''Get normalized_text counts for the given type_, ner_label types.'''

    text_agg = A('terms', field="normalized_text")

    s = (
        Span.search()
        .query('match', doctype=Doctype.SPAN)
        .query('match', type_=span_type)
        .query('match', label=ner_labels)
        .query('terms' if isinstance(article_id, list) else 'term', article_id=article_id)
    )

    s.aggs.bucket('normalized_text', text_agg)
    r = s.execute()

    return [(y["key"], y["doc_count"]) for y in r.aggs["normalized_text"].buckets]

def get_record_counts():
    '''Get overall record counts by doctype.'''
    s = (Article.search()
        .query('terms', doctype=[Doctype.ARTICLE, Doctype.SENTENCE, Doctype.SPAN])
        .query(~Q('term', type_=SpanTypes.SVO_TRIPLE))
    )
    d = get_most_common(search=s, field='doctype')
    return dict(sorted(d.items()))

def get_label_counts():
    '''Get overall label counts for NER spans.'''
    s = Article.search().filter('term', doctype=Doctype.SPAN).filter('term', type_=SpanTypes.NAMED_ENTITY)
    d = get_most_common(search=s, field='label')
    return dict(sorted(d.items()))

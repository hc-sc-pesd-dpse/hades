import json
from datetime import datetime

from elasticsearch.dsl import (
    Date,
    Document,
    Integer,
    Keyword,
    Text,
    connections,
)

from common import config
from common.utilities import get_utcnow

from .analyzers import better_analyzer
from .enums import Doctype

# Set default connection to ES for all document models.
# When using multiprocessing during document save, best to set a short timeout and allow retries.
connections.create_connection(
    hosts=[config.ES_URL],
    verify_certs=False,
    ssl_show_warn=False,
    request_timeout=60,
    max_retries=3,
    retry_on_timeout=True,
)


class Base(Document):

    '''Base class with utility functions for ES document models.'''

    doctype = Keyword()
    created = Date()
    modified = Date()

    class Index:
        name = config.ES_INDEX_NAME

    def set_added_fields(self):
        '''Set metadata fields. Can override this when inheriting from Base.'''
        self.created = get_utcnow()

    def save(self, **kwargs):
        '''Customize save method to automatically set fields upon saving.'''
        self.set_added_fields()
        return super().save(**kwargs)

    def update(self, **kwargs):
        '''Customize update method to automatically set modified upon modifying.'''
        kwargs.update({'modified': get_utcnow()})
        return super().update(**kwargs)

    def serialize_to_json(self, include_meta:bool=False):
        '''Serialize to json.'''
        if include_meta:
            d = self.to_dict(include_meta=include_meta)
            for k, v in d['_source'].items():
                if isinstance(v, datetime):
                    d['_source'][k] = v.strftime('%Y-%m-%dT%H:%M:%S%z')
        else:
            d = self.to_dict()
            for k, v in d.items():
                if isinstance(v, datetime):
                    d[k] = v.strftime('%Y-%m-%dT%H:%M:%S%z')
        return json.dumps(d)


class Substance(Base):

    '''
    Use casrn as unique id and include as field for sorting.
    >>> Substance(meta={'id':x}, casrn=x, name=y)
    '''

    casrn = Keyword()
    name = Text(analyzer=better_analyzer, term_vector='with_positions_offsets', fields={'keyword': Keyword()})

    def set_added_fields(self):
        self.doctype = Doctype.SUBSTANCE
        super().set_added_fields()


class Article(Base):

    title = Text(analyzer=better_analyzer, term_vector='with_positions_offsets')
    abstract = Text(analyzer=better_analyzer, term_vector='with_positions_offsets')
    journal = Text(analyzer=better_analyzer, term_vector='with_positions_offsets', fields={'keyword': Keyword()})
    year = Keyword()
    volume = Keyword()
    pages = Keyword()
    first_author = Text(analyzer=better_analyzer, term_vector='with_positions_offsets', fields={'keyword': Keyword()})
    reference = Keyword()
    casrn = Keyword(multi=True) # List of casrns article is associated with.
    created = Date()
    

    def set_added_fields(self):
        self.doctype = Doctype.ARTICLE
        super().set_added_fields()


class ArticleIdentifier(Base):

    '''
    Use article identifier as unique id (e.g. pmid, doi) and include as field for sorting.
    >>> ArticleIdentifier(meta={'id':x}, identifier=x, identifier_type=y)
    '''

    identifier = Keyword()
    identifier_type = Keyword()
    article_id = Keyword()  # parent id

    def set_added_fields(self):
        self.doctype = Doctype.ARTICLE_IDENTIFIER
        super().set_added_fields()


class Sentence(Base):

    text = Keyword()
    article_id = Keyword()  # parent id

    def set_added_fields(self):
        self.doctype = Doctype.SENTENCE
        super().set_added_fields()


class Span(Base):

    origin = Keyword()
    type_ = Keyword()
    label = Keyword()
    raw_text = Keyword()
    normalized_text = Keyword()
    standardized_text = Keyword()
    start = Integer()
    end = Integer()
    start_char = Integer()
    end_char = Integer()
    sentence_id = Keyword()  # parent id
    article_id = Keyword()  # grandparent id

    def set_added_fields(self):
        self.doctype = Doctype.SPAN
        super().set_added_fields()


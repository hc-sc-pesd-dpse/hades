from rich import print

from db.enums import Doctype, SpanTypes
from db.models import Article
from db.queries import ArticleSearch, get_spans_and_entity_counts

if __name__ == '__main__':

    casrn = '98-01-1'

    # Example of faceted search on articles by casrn.
    s = ArticleSearch(query=casrn)
    r = s.execute()
    print(r.facets.to_dict())
    print(f'Took {r.took} milliseconds')

    # Get all article ids for given casrn.
    s = Article.search().query('match', doctype=Doctype.ARTICLE).query('match', casrn=casrn)
    article_ids = [x.meta.id for x in s.scan()]

    # Example of span query using article ids. Includes nested entity count aggregation.
    r = get_spans_and_entity_counts(type_=SpanTypes.NAMED_ENTITY, size=25, article_id=article_ids)
    print(r.aggs.to_dict())
    print(f'Took {r.took} milliseconds')

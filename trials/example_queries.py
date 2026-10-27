import argparse
import os

from rich import print

from db.enums import Doctype, SpanTypes
from db.models import Article
from db.queries import ArticleSearch, get_spans_and_entity_counts


def get_args():
    '''Get CLI arguments.'''
    app_name = os.path.splitext(os.path.basename(__file__))[0]
    parser = argparse.ArgumentParser(app_name)
    parser.add_argument('-c', '--casrn', required=True, type=str, help='query by casrn')
    return parser.parse_args()


if __name__ == '__main__':

    args = get_args()

    # Example of faceted search on articles by casrn.
    s = ArticleSearch(query=args.casrn)
    r = s.execute()
    print(r.facets.to_dict())
    print(f'Took {r.took} milliseconds')

    # Get all article ids for given casrn.
    s = Article.search().query('match', doctype=Doctype.ARTICLE).query('match', casrn=args.casrn)
    article_ids = [x.meta.id for x in s.scan()]

    # Example of span query using article ids. Includes nested entity count aggregation.
    r = get_spans_and_entity_counts(type_=SpanTypes.NAMED_ENTITY, size=25, article_id=article_ids)
    print(r.aggs.to_dict())
    print(f'Took {r.took} milliseconds')

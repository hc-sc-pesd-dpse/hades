import argparse
import os

from elasticsearch.dsl import Q
from rich import print

from db.enums import Doctype, NERLabels, SpanTypes
from db.models import Article
from db.queries import ArticleSearch, get_most_common, get_spans_and_entity_counts


def get_args():
    '''Get CLI arguments.'''
    app_name = os.path.splitext(os.path.basename(__file__))[0]
    parser = argparse.ArgumentParser(app_name)
    parser.add_argument('-c', '--casrn', required=True, type=str, help='query by casrn')
    return parser.parse_args()


if __name__ == '__main__':

    # args = get_args()

    # # Example of faceted search on articles by casrn.
    # s = ArticleSearch(query=args.casrn)
    # r = s.execute()
    # print(r.facets.to_dict())
    # print(f'Took {r.took} milliseconds')

    # # Get all article ids for given casrn.
    # s = Article.search().query('match', doctype=Doctype.ARTICLE).query('match', casrn=args.casrn)
    # article_ids = [x.meta.id for x in s.scan()]

    # # Example of span query using article ids. Includes nested entity count aggregation.
    # r = get_spans_and_entity_counts(type_=SpanTypes.NAMED_ENTITY, size=25, article_id=article_ids)
    # print(r.aggs.to_dict())
    # print(f'Took {r.took} milliseconds')

    # -------------------------------------------------
    # Get overall counts/stats.
    s = (Article.search()
        .query('terms', doctype=[Doctype.ARTICLE, Doctype.SENTENCE, Doctype.SPAN])
        .query(~Q('term', type_=SpanTypes.SVO_TRIPLE))
    )
    record_counts = get_most_common(search=s, field='doctype')
    record_counts = dict(sorted(record_counts.items()))
    print(f'{record_counts = }')

    # Labels.
    s = Article.search().filter('term', doctype=Doctype.SPAN).filter('term', type_=SpanTypes.NAMED_ENTITY)
    label_counts = get_most_common(search=s, field='label')
    label_counts = dict(sorted(label_counts.items()))
    print(f'{label_counts = }')

    # Species.
    s = Article.search().filter('term', doctype=Doctype.SPAN).filter('term', type_=SpanTypes.NAMED_ENTITY).filter('term', label=NERLabels.SPECIES)
    species_counts = get_most_common(search=s, field='normalized_text', size=5)
    # species_counts = dict(sorted(species_counts.items()))
    print(f'{species_counts = }')
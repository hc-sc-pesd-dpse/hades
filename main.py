import argparse
import json
import os
from pathlib import Path

from rich import print

from common import config
from db.enums import Doctype
from db.models import Article, ArticleIdentifier, Sentence, Span, Substance
from pipeline.framework import Data


def process(filepath:Path) -> tuple[Data,float]:
    '''
    Handle article data.

    Parameters:
        filepath: file path of article data

    Returns:
        data: extracted & transformed data
        timing: pipeline execution time

    Example:
        >>> data, timing = process(filepath=Path("/path/to/article_data.jsonl"))
    '''
    from pipeline import implementation
    from pipeline.framework import Pipeline
    pipeline = Pipeline(
        extractor=implementation.COMPONENTS[config.EXTRACTOR](),
        transformer=implementation.COMPONENTS[config.TRANSFORMER](),
        loader=implementation.COMPONENTS[config.LOADER](),
    )
    data, timing = pipeline.run(
        filepath=filepath,
        extractor_parameters=config.EXTRACTOR_PARAMETERS,
        transformer_parameters=config.TRANSFORMER_PARAMETERS,
        loader_parameters=config.LOADER_PARAMETERS,
        compute_parameters=config.COMPUTE_PARAMETERS,
    )
    return data, timing

def substance_etl(filepath:Path, commit:bool=False):
    '''Load substance data into database.'''

    from common.utilities import read_jsonl

    data = read_jsonl(filepath=filepath)
    substances = []
    for x in data:
        if x['inventory_shortname'] == 'DSL' and x.get('casrn'):
            s = Substance(meta={'id':x['casrn']}, casrn=x['casrn'], name=x.get('substance_name'))
            substances.append(s)
    if commit:
        for x in substances:
            x.save()

def print_config():
    '''Print config to stdout.'''
    from mixins import mixins
    from nlp import nlp
    from pipeline import implementation
    print(
        'Registered mixins',
        f'{mixins.COMPONENTS = }',
        '',
        'Registered pipeline components',
        f'{implementation.COMPONENTS = }',
        '',
        'Registered NLP components',
        f'{nlp.COMPONENTS = }',
        '',
        'Configuration',
        json.dumps(config.d, indent=2),
        '',
        sep='\n'
    )

def get_args():
    '''Get CLI arguments.'''
    app_name = os.path.splitext(os.path.basename(__file__))[0]
    parser = argparse.ArgumentParser(app_name)
    parser.add_argument('-c', '--commit', action='store_true', required=False, help='commit changes')
    parser.add_argument('-s', '--substance_etl', action='store_true', required=False, help='run substance etl')
    parser.add_argument('-a', '--article_etl', action='store_true', required=False, help='run article etl')
    parser.add_argument('-q', '--queries', action='store_true', required=False, help='run queries')
    parser.add_argument('-d', '--doc_stats', type=int, required=False, help='run stats for given document id')
    return parser.parse_args()


if __name__ == '__main__':

    args = get_args()

    if args.substance_etl:
        print_config()
        print('Running substance ETL...')
        substance_etl(filepath=config.SUBSTANCE_PATH, commit=True)
        n_subs = Substance.search().query('match', doctype=Doctype.SUBSTANCE).count()
        print(f'{n_subs = }')

    elif args.article_etl:
        print_config()
        print('Running article ETL...')
        data, elapsed = process(filepath=config.INPUT_PATH)
        n_doc = Article.search().query('match', doctype=Doctype.ARTICLE).count()
        n_sent = Sentence.search().query('match', doctype=Doctype.SENTENCE).count()
        n_span = Span.search().query('match', doctype=Doctype.SPAN).count()
        print(f'{elapsed = }, {n_doc = }, {n_sent = }, {n_span = }')
        print(f'{elapsed / n_doc = }')
        print(f'{elapsed / n_sent = }')
        print(f'{elapsed / n_span = }')

    elif args.queries:
        from db.queries import get_counts
        print('Record counts by table')
        counts, timing = get_counts()
        print(counts)
        print(f'Took {timing:.3f} s')

    elif args.doc_stats:
        from db.stats import get_stats
        print(f'Getting stats for document id = {args.doc_stats} ...')
        d, timing = get_stats(document_ids=[args.doc_stats], column='raw_text')
        print(d)
        print(f'Took {timing:.3f} s')


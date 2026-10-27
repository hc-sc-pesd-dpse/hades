'''
Manage Elasticsearch data, indices, and mappings.
'''

import argparse
import os

from elasticsearch_dsl import Q

from common import config
from db.enums import Doctype
from db.models import Article, ArticleIdentifier, Sentence, Span, Substance

# from db.operations import export_csv, export_json, export_jsonl, load_fixture


def create_es_index(commit:bool=False):
    '''Create/update index and data models in Elasticsearch.'''
    classes = [Article, ArticleIdentifier, Sentence, Span, Substance]
    if commit:
        print(f'Creating/updating ES index {config.ES_INDEX_NAME} on {config.ES_URL}...')
        for cls in classes:
            print(f'Creating/updating data model for {cls.__name__}')
            cls.init()
    else:
        print(f'Would create/update ES index {config.ES_INDEX_NAME} on {config.ES_URL} using classes {classes}')
        print('Use -c to commit')

def get_args():
    '''Get command line arguments passed to script.'''
    app_name = os.path.splitext(os.path.basename(__file__))[0]
    parser = argparse.ArgumentParser(app_name)
    parser.add_argument('-c', '--commit', action='store_true', required=False)
    parser.add_argument('-i', '--init', action='store_true', required=False)
    parser.add_argument('-d', '--delete', action='store_true', required=False)
    parser.add_argument('-e', '--export', action='store_true', required=False)
    parser.add_argument('-f', '--format', required=False, type=str, choices=['json', 'jsonl', 'csv'])
    parser.add_argument('--etl', action='store_true', required=False)
    parser.add_argument('-p', '--path', type=str, default=None, required=False)
    parser.add_argument('-l', '--load_fixture', action='store_true', required=False)
    parser.add_argument('-n', '--filename', type=str, default=None, required=False)
    return parser.parse_args()


if __name__ == '__main__':

    args = get_args()

    if args.init:
        create_es_index(commit=args.commit)
    if args.delete:
        # Delete all records matching query.
        # NOTE: USE WITH CAUTION! EXPORT DATA FIRST TO HAVE A BACKUP!
        query = Substance.search().query('match_all')
        # query = Substance.search().query('match', doctype=Doctype.SUBSTANCE)
        # query = Substance.search().query(~Q('exists', field='doctype'))
        if args.commit:
            print(f'Deleting {query.count()} records matching query {query.to_dict()}')
            response = query.delete()
            print(response)
        else:
            print(f'Would delete {query.count()} records matching query {query.to_dict()}')
            print('Use -c to commit')
    # if args.export:
    #     # Export all records matching query to specified file format.
    #     doctype = Doctype.SUBSTANCE.value
    #     cls = Substance
    #     query = cls.search().query('match', doctype=doctype).query('match', ok=True)
    #     print(f'Exporting {query.count()} records matching {query.to_dict()}')
    #     if args.format == 'jsonl':
    #         export_jsonl(cls, query, doctype, include_meta=False)
    #     elif args.format == 'json':
    #         export_json(cls, query, doctype)
    #     elif args.format == 'csv':
    #         export_csv(cls, query, doctype)
    # if args.load_fixture:
    #     load_fixture(filename=args.filename)
from datetime import datetime
from typing import Tuple, Union

import pandas as pd
from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk
from elasticsearch_dsl import Search

from core.settings import SETTINGS
from core.utilities import get_filepath, read_jsonl, write_json, get_timestamp
from db.models import Product


def _get_filepath(cls:Product, query:Search, doctype:str, ext:str):
    filename = f'{cls.Index.name}_{doctype}_{get_timestamp()}.{ext}'
    filepath = get_filepath(filename)
    print(f'Exporting {query.count()} records to {filepath}')
    return filepath

def export_jsonl(cls:Product, query:Search, doctype:str, include_meta:bool=False, eol:str='\n'):
    filepath = _get_filepath(cls, query, doctype, ext='jsonl')
    with open(filepath, 'w') as f:
        for x in query.scan():
            f.write(x.serialize_to_json(include_meta=include_meta) + eol)

def export_json(cls:Product, query:Search, doctype:str):
    filename = f'{cls.Index.name}_{doctype}_{get_timestamp()}.json'
    filepath = get_filepath(filename)
    print(f'Exporting {query.count()} records to {filepath}')
    data = [x.to_dict() for x in query.scan()]
    for d in data:
        for k, v in d.items():
            if isinstance(v, datetime):
                d[k] = v.strftime('%Y-%m-%dT%H:%M:%S%z')
    write_json(data, filename)

def export_csv(cls:Product, query:Search, doctype:str):
    filepath = _get_filepath(cls, query, doctype, ext='csv')
    data = [x.to_dict() for x in query.scan()]
    df = pd.DataFrame(data)
    df.to_csv(filepath, index=False)

def load(cls:Product, data:dict, commit:bool=False) -> Tuple[Product, str]:
    obj = cls(**data)
    if commit:
        response = obj.save()
        return obj, response
    return obj, None

def load_fixture(filename:str):
    '''Load data from jsonl fixture into ES, preserving original id.'''
    client = Elasticsearch(hosts=[SETTINGS.ES_HOST], timeout=60)
    bulk(client, read_jsonl(filename))

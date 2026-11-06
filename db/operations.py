from pathlib import Path

from elasticsearch import Elasticsearch
from elasticsearch.dsl import Search
from elasticsearch.helpers import bulk

from common import config
from common.utilities import get_timestamp, read_jsonl
from db.enums import Doctype


def export_jsonl(cls, query:Search, doctype:Doctype, include_meta:bool=True, eol:str='\n'):
    '''Export records matching a given Search instance as jsonl.'''
    filename = f'{cls.Index.name}_{doctype}_{get_timestamp()}.jsonl'
    filepath = config.DATA_PATH / filename
    with open(filepath, 'w') as f:
        for x in query.scan():
            f.write(x.serialize_to_json(include_meta=include_meta) + eol)

def load_fixture(filepath:Path):
    '''Load data from jsonl fixture into ES, preserving original id.'''
    client = Elasticsearch(
        hosts=[config.ES_URL],
        verify_certs=False,
        ssl_show_warn=False,
        request_timeout=60,
        max_retries=3,
        retry_on_timeout=True,
    )
    print(f'Loading data into {config.ES_URL}/{config.ES_INDEX_NAME} from {filepath}')
    return bulk(client=client, actions=read_jsonl(filepath=filepath))

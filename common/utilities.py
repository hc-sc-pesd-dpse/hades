'''
Common utility functions.
'''

import datetime
import itertools
import json
import time
import uuid
from functools import wraps
from pathlib import Path


def get_utcnow() -> datetime:
    '''Get current timezone-aware UTC datetime.'''
    return datetime.datetime.now(datetime.UTC)

def get_timestamp(fmt:str='%Y%m%dT%H%M%S%Z') -> str:
    '''Get timestamp.'''
    return get_utcnow().strftime(fmt)

def timer(func):
    '''Timer decorator.'''
    @wraps(func)
    def wrapper(*args, **kwargs):
        t_start = time.perf_counter()
        value = func(*args, **kwargs)
        t_elapsed = time.perf_counter() - t_start
        return value, t_elapsed
        # print(f'Function: {func.__name__}, elasped time (s): {t_elapsed:0.6f}')
        # return value
    return wrapper

def flatten(list_of_lists:list[list]) -> list:
    '''Flatten one level of nesting.'''
    return itertools.chain.from_iterable(list_of_lists)

def read_json(filepath:Path):
    with open(filepath, 'r') as f:
        return json.load(f)

def read_jsonl(filepath:Path):
    with open(filepath, 'r') as f:
        for x in f:
            yield json.loads(x)

def get_uuid() -> str:
    return str(uuid.uuid4())

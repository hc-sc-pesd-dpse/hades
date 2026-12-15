'''
Common utility functions.
'''

import datetime
import html
import itertools
import json
import re
import time
import unicodedata
import uuid
from functools import wraps
from pathlib import Path

from bs4 import BeautifulSoup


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

def remove_html_tags(s: str) -> str:
    """
    Return a cleaned string from a string containing html tags
    """
    soup = BeautifulSoup(s, "html.parser")
    s = soup.get_text()

    return s

def clean_string(s:str, keep_linebreaks:bool=True) -> str:
    '''
    Return a cleaned string.
    Convert html entities like &nbsp; and &mdash;
    Normalize unicode since it may contain things like non-breaking space \xa0.
    '''
    if isinstance(s, str):
        s = html.unescape(s)
        s = unicodedata.normalize('NFKD', s)
        if keep_linebreaks:
            s = re.sub(r'\t|\r', ' ', s) # Tab, linefeed.
        else:
            s = re.sub(r'\t|\r|\n', ' ', s) # Tab, linefeed, newline.
            s = re.sub(r'\s+', ' ', s) # Multiple adjacent whitespace.
        s = re.sub(r'—|\u2010|\u2011|\u2012|\u2013|\u2014|\u2015|\u2212', '-', s) # Handle common unicode hyphens/dashes.
        s = re.sub('′|’', "'", s) # Replace other single quotes with standard single quote.
        s = re.sub('\u200b', '', s) # Replace zero-width space.
        s = re.sub(r'É', r'é', s, flags=re.IGNORECASE)   # Replace combination of \u0301 (combining acute accent) and E with single character é.
        s = s.strip()
    return s

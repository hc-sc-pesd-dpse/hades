import html
import re
import unicodedata
import os


def clean_string(s:str) -> str:
    '''
    Return a cleaned string.
    Convert html entities like &nbsp; and &mdash;
    Normalize unicode since it may contain things like non-breaking space \xa0.
    '''
    if isinstance(s, str):
        s = html.unescape(s)
        s = unicodedata.normalize('NFKD', s)
        s = re.sub(r'\t|\r|\n', ' ', s) # Tab, linefeed, newline.
        s = re.sub(r'\s+', ' ', s) # Multiple adjacent whitespace.
        s = re.sub(r'—|\u2010|\u2011|\u2012|\u2013|\u2014|\u2015|\u2212', '-', s) # Handle all unicode hyphens/dashes.
        s = s.strip()
    return s

def check_file_exist(path: str) -> bool:
    return os.path.isfile(path)
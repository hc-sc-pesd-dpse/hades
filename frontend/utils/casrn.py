'''
CASRN Validation
'''

import re
from typing import Union

from frontend.utils.generic import clean_string

casrn_matcher = re.compile(r'^(?P<casrn>\d{2,7}-\d{2}-\d{1})$')
digit_matcher = re.compile(r'\d')


def validate_casrn_checkdigit(casrn:str) -> bool:
    '''
    Validate CAS RN using checkdigit.
    See: https://www.cas.org/support/documentation/chemical-substances/checkdig
    '''
    digits = re.findall('\d', casrn)
    digits = [int(x) for x in digits]
    checkdigit = digits[-1]
    sum_ = 0
    for i, x in enumerate(reversed(digits[:-1])):
        sum_ += (i + 1) * x
    return (sum_ % 10) == checkdigit

def casrn_to_int(s:str) -> int:
    '''Convert casrn from str to int.'''
    if isinstance(s, str):
        digits = digit_matcher.findall(s)
        digits = ''.join(digits)
        if digits:
            return int(digits)
    return s

def fix_casrn(x:Union[str, int, float]) -> str:
    '''Add dashes to casrn.'''
    x = str(x)
    if '-' not in x:
        return '{}-{}-{}'.format(x[:-3], x[-3:-1], x[-1])
    return x

def clean_casrn(s:str) -> str:
    '''Clean string and remove any leading zeros.'''
    if s := clean_string(s):
        return s.lstrip('0')

def validate_casrn(casrn:str) -> bool:
    '''Fully validate a casrn.'''
    if isinstance(casrn, str) and casrn_matcher.search(casrn) and casrn_to_int(casrn) >= 50000 and validate_casrn_checkdigit(casrn):
        return True
    return False

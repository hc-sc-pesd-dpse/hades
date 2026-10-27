'''
Logging mixins.
Adapted from example at https://glinteco.com/en/post/tips-python-mixins-loggingmixin/

Configure logging in config.py with e.g.
>>> mixins.configure_logging_json(
>>>     level=d['logging']['level'],
>>>     output=d['logging']['output'],
>>>     filepath=Path(d['logging']['filepath'])
>>> )
>>> mixins.correlation_id.set(d['logging']['correlation_id'])

Add mixin to any class using inheritance, e.g.
>>> class PopplerExtractor(JsonlLoggingMixin):
>>>     pass

Call mixin in class using e.g.
>>> self.info(f'Extracting text from {self.filepath}')

Can add extra kwargs to method call and have them appear in the log, e.g.
>>> self.info('pipeline.run', item_id=item_id, params=params)
'''

import contextvars
import datetime
import functools
import json
import logging
import time
from typing import Any, Literal

COMPONENTS:dict[str,Any] = {}


# Default context variable to track which package resulted in which log records.
# Use e.g. mixins.correlation_id.set('table_extraction_test') in config.py to set this.
correlation_id = contextvars.ContextVar('correlation_id', default='-')


class JsonFormatter(logging.Formatter):

    '''Custom json formatter for logging.'''

    def format(self, record):
        payload = {
            'ts': datetime.datetime.now(tz=datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f%Z'),
            'level': record.levelname,
            'logger': record.name,
            'msg': record.getMessage(),
        }
        fields = getattr(record, 'fields', None)
        if isinstance(fields, dict):
            payload.update(fields)
        return json.dumps(payload, ensure_ascii=False)


def configure_logging_json(level:str='INFO', output:Literal['file', 'stream']='file', filepath:str='log.jsonl'):
    '''Configure logging. Call this in e.g. config.py'''
    if output == 'file':
        handler = logging.FileHandler(filename=filepath)
    elif output == 'stream':
        handler = logging.StreamHandler()
    else:
        raise ValueError(f'Unsupported logging output "{output}"')
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(getattr(logging, level.upper(), logging.INFO))


def register(cls):
    '''Register a class as a mixin component.'''
    COMPONENTS[cls.__name__] = cls
    return cls


class GenericLoggingMixin:

    '''Generic logging mixin.'''

    @property
    def logger(self):
        return logging.getLogger(f'{self.__class__.__module__}.{self.__class__.__name__}')


@register
class JsonlLoggingMixin(GenericLoggingMixin):

    '''JSONL logging mixin.'''

    def log(self, level:int, msg:str, **fields):
        fields.setdefault('correlation_id', correlation_id.get())
        self.logger.log(level, msg, extra={'fields': fields})

    def debug(self, msg:str, **fields):
        self.log(logging.DEBUG, msg, **fields)

    def info(self, msg:str, **fields):
        self.log(logging.INFO, msg, **fields)

    def warn(self, msg:str, **fields):
        self.log(logging.WARNING, msg, **fields)

    def error(self, msg:str, **fields):
        self.log(logging.ERROR, msg, **fields)

    def is_debug(self) -> bool:
        return self.logger.isEnabledFor(logging.DEBUG)

    def timed(self, name=None):
        '''Not sure how this is supposed to be used...'''
        def deco(func):
            label = name or func.__name__
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                t0 = time.perf_counter()
                try:
                    return func(*args, **kwargs)
                finally:
                    self.info('timed', op=label, ms=round((time.perf_counter() - t0) * 1000, 2))
            return wrapper
        return deco


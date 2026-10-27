'''
Uses dependency injection/inversion design pattern to define generic ETL pipeline.
'''

import multiprocessing
from abc import ABC, abstractmethod
from functools import partial
from pathlib import Path
from typing import Any

from common.utilities import timer

# Define custom data type.

type Data = dict[str, Any]


# Define abstract classes.

class Extractor(ABC):

    @abstractmethod
    def extract(self, filepath:Path, *args, **kwargs) -> list[dict]:
        pass


class Transformer(ABC):

    @abstractmethod
    def transform(self, d:dict, *args, **kwargs) -> Data:
        pass


class Loader(ABC):

    @abstractmethod
    def load(self, data:Data, *args, **kwargs) -> None:
        pass


class Lookup(ABC):

    @abstractmethod
    def get_names(self, casrn:str) -> list[str]:
        '''Given a casrn, return its associated names as a list of str.'''
        pass


class Pipeline:

    '''
    ETL pipeline specified by constructor dependency injection.
    Dependencies must implement the methods defined in the abstract classes.
    '''

    def __init__(self, extractor:Extractor, transformer:Transformer, loader:Loader):
        self.extractor = extractor
        self.transformer = transformer
        self.loader = loader

    def tl(self, filepath:Path, transformer_parameters:dict, loader_parameters:dict, d:dict):
        data = self.transformer.transform(d=d, **transformer_parameters)
        self.loader.load(data=data, input_filepath=filepath, **loader_parameters)
        return data

    @timer
    def run(self, filepath:Path, extractor_parameters:dict, transformer_parameters:dict, loader_parameters:dict, compute_parameters:dict):
        input_data = self.extractor.extract(filepath=filepath, **extractor_parameters)
        objects = []
        if compute_parameters['mode'] == 'serial':
            for d in input_data:
                data = self.transformer.transform(d=d, **transformer_parameters)
                self.loader.load(data=data, input_filepath=filepath, **loader_parameters)
                objects.append(data)
        elif compute_parameters['mode'] == 'parallel':
            # TODO: get parallel processing working. tl() should likely be outside Pipeline
            batch = []
            func = partial(self.tl, filepath=filepath, transformer_parameters=transformer_parameters, loader_parameters=loader_parameters)
            for i, x in enumerate(input_data):
                if i % 10000 == 0:
                    with multiprocessing.Pool(processes=compute_parameters['n_processes']) as pool:
                        objects.extend(pool.map(func, batch))
                    batch = []
                else:
                    batch += x
        return input_data, objects

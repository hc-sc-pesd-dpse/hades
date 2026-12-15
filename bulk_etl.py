'''
Refactor of ETL using ES bulk function.
Much faster than using ORM .save() method on each instance.
'''

import argparse
import json
import os
from collections.abc import Callable, Iterable
from pathlib import Path

from elasticsearch import Elasticsearch
from elasticsearch.exceptions import NotFoundError
from elasticsearch.helpers import bulk
from rich import print
from textacy import extract as textract

from common import config
from common.utilities import flatten, get_utcnow, get_uuid, read_jsonl, timer
from db.enums import Doctype
from db.models import Article, ArticleIdentifier, Sentence, Span, Substance
from nlp import nlp
from services.lookup import pmid_casrn_mapping

ID_TYPES = ('pmid', 'pmcid', 'doi')
SVO_KEYS = ('subject', 'verb', 'object')

client = Elasticsearch(
    hosts=[config.ES_URL],
    verify_certs=False,
    ssl_show_warn=False,
    timeout=60,
    max_retries=3,
    retry_on_timeout=True,
)


def prep_all_substances(filepath:Path) -> Iterable[dict]:
    '''Prepare bulk load actions for all substances.'''
    data = read_jsonl(filepath=filepath)
    for x in data:
        if x['inventory_shortname'] == 'DSL' and x.get('casrn'):
            s = Substance(
                meta={'id':x['casrn']},
                casrn=x['casrn'],
                name=x.get('substance_name'),
                doctype=Doctype.SUBSTANCE,
                created=get_utcnow()
            )
            yield s.to_dict(include_meta=True)

@timer
def load_fixture(func:Callable, **kwargs):
    '''Load data in bulk into ES.'''
    print(f'Loading data into {config.ES_URL}/{config.ES_INDEX_NAME} using {func.__name__} and {kwargs}')
    return bulk(client=client, actions=func(**kwargs))

def prep_ner_spans(sentence:Sentence) -> Iterable[Span]:
    '''Use spacy NER model to prepare spans.'''
    doc = nlp.NER_MODEL(sentence.text)
    return [
        Span(
            origin = 'SPACY',
            type_='NAMED_ENTITY',
            label=x.label_,
            raw_text=x.text,
            normalized_text=x.text.lower(), # TODO: correctly normalize text, e.g. from tokens or by lemmatizing and lowercasing span
            start=x.start,
            end=x.end,
            start_char=x.start_char,
            end_char=x.end_char,
            article_id=sentence.article_id,
            sentence_id=sentence.meta.id,
            doctype=Doctype.SPAN,
            created=get_utcnow(),
        )
        for x in doc.ents
    ]

def prep_svo_spans(sentence:Sentence) -> Iterable[Span]:
    '''Use standard spacy model and textacy to prepare SVO spans.'''
    doc = config.SENTENCIZER_MODEL(sentence.text)
    spans = []
    for x in textract.subject_verb_object_triples(doc):
        for y in SVO_KEYS:
            t = getattr(x, y)
            s = Span(
                origin = 'SPACY',
                type_='SVO_TRIPLE',
                label = y.upper(),
                raw_text = ' '.join(z.text for z in t),
                normalized_text = ' '.join(z.lemma_.lower() for z in t),
                start = t[0].i,
                end = t[-1].i + 1,
                start_char = t[0].idx,
                end_char = t[-1].idx + len(t[-1].text),
                article_id=sentence.article_id,
                sentence_id=sentence.meta.id,
                doctype=Doctype.SPAN,
                created=get_utcnow(),
            )
            spans.append(s)
    return spans

def prep_spans(sentence:Sentence, funcs:list[Callable]) -> list[Span]:
    '''Prepare all span types using multiple NLP models.'''
    spans = []
    for func in funcs:
        spans.extend(func(sentence))
    return spans

def prep_sentences(article:Article) -> Iterable[Sentence]:
    '''Prepare Sentence instances from text.'''
    text=f"{article.title} {article.abstract}"
    doc = config.SENTENCIZER_MODEL(text)
    return [
        Sentence(
            meta={'id': get_uuid()},
            text=str(x),
            article_id=article.meta.id,
            doctype=Doctype.SENTENCE,
            created=get_utcnow(),
        )
        for x in doc.sents
    ]

def prep_identifiers(d:dict) -> Iterable[list[bool, ArticleIdentifier]]:
    '''Prepare ArticleIdentifier instances.'''
    ais = []
    for t in ID_TYPES:
        if d.get(t):
            try:
                a = ArticleIdentifier.get(id=d.get(t))
                ais.append([True, a])
            except NotFoundError as _:
                a = ArticleIdentifier(
                    meta={'id': d.get(t)},
                    identifier=d.get(t),
                    identifier_type=t,
                    article_id=d.get('article_id'),
                    doctype=Doctype.ARTICLE_IDENTIFIER,
                    created=get_utcnow(),
                )
                ais.append([False, a])
    return ais

def prep_article(d:dict) -> Article:
    '''Prepare an Article instance.'''
    doc = Article(
        meta={'id': d['article_id']},
        title=d['title'],
        abstract=d['abstract'],
        journal=d.get('journal'),
        year=d.get('year'),
        volume=d.get('volume'),
        pages=d.get('pages'),
        first_author=d.get('first_author'),
        reference=d.get('reference'),
        casrn = d.get('casrn'),
        doctype=Doctype.ARTICLE,
        created=get_utcnow(),
    )
    return doc

def prep_substances(d:dict) -> list[Substance]:
    '''Check if substances exist in ES, else create Substance new instances.'''
    substances = []
    for x in d.get('casrn'):
        try:
            Substance.get(id=x)
        except NotFoundError as _:
            substances.append(Substance(meta={'id': x}, casrn=x, doctype=Doctype.SUBSTANCE, created=get_utcnow()))
    return substances

def transform_single(d:dict, threshold:float=0.95) -> dict:
    '''Transform single article meeting relevance score threshold into data model instances.'''
    if d.get('relevance_score') and d.get('relevance_score') >= threshold:
        d['article_id'] = get_uuid()
        d['casrn'] = [y for y in pmid_casrn_mapping.get(d['pmid'])]
        identifiers = prep_identifiers(d=d)
        if any(y[0] for y in identifiers):
            # Skip if document already exists.
            return {}
        identifiers = [y[1] for y in identifiers if y[0]==False]
        article = prep_article(d=d)
        sentences = prep_sentences(article=article)
        spans = flatten([prep_spans(sentence=y, funcs=[prep_ner_spans, prep_svo_spans]) for y in sentences])
        substances = prep_substances(d)
        return dict(
            article = article,
            identifiers = identifiers,
            sentences = sentences,
            spans = spans,
            substances = substances,
        )
    return {}

def extract_transform(filepath:Path) -> Iterable[dict]:
    '''Extract and transform article data from given filepath, yielding dicts of actions suitable for use with bulk().'''
    with open(filepath, 'r') as f:
        for x in f:
            d = json.loads(x)
            objects = transform_single(d=d, threshold=config.TRANSFORMER_PARAMETERS['threshold'])
            for v in objects.values():
                if isinstance(v, Article):
                    yield v.to_dict(include_meta=True)
                else:
                    for y in v:
                        yield y.to_dict(include_meta=True)

def get_args():
    '''Get CLI arguments.'''
    app_name = os.path.splitext(os.path.basename(__file__))[0]
    parser = argparse.ArgumentParser(app_name)
    parser.add_argument('-c', '--commit', action='store_true', required=False, help='commit changes')
    parser.add_argument('-s', '--substance_etl', action='store_true', required=False, help='run substance etl')
    parser.add_argument('-a', '--article_etl', action='store_true', required=False, help='run article etl')
    parser.add_argument('-t', '--svo_triple_etl', action='store_true', required=False, help='run svo triple etl')
    return parser.parse_args()


if __name__ == '__main__':

    args = get_args()

    if args.substance_etl:
        response, timing = load_fixture(func=prep_all_substances, filepath=config.SUBSTANCE_PATH)
        print(f'{response = }')
        print(f'{timing = :.3f} s')
        rate = timing / response[0]
        print(f'{rate = } s / record')

    elif args.article_etl:
        response, timing = load_fixture(func=extract_transform, filepath=config.INPUT_PATH)
        print(f'{response = }')
        print(f'{timing = :.3f} s')
        rate = timing / response[0]
        print(f'{rate = } s / record')

    elif args.svo_triple_etl:
        q = Sentence.search().query('match', doctype=Doctype.SENTENCE)
        for x in q.scan():
            spans = prep_svo_spans(sentence=x)
            actions = (y.to_dict(include_meta=True) for y in spans)
            bulk(client=client, actions=actions)


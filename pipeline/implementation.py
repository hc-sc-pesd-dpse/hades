import json
import multiprocessing
from functools import partial
from io import BytesIO
from pathlib import Path
from typing import Any

import pandas as pd
from bs4 import BeautifulSoup
from elasticsearch.exceptions import NotFoundError
from textacy import extract as textract

from common import config
from common.utilities import flatten, get_uuid, timer
from db.models import Article, ArticleIdentifier, Sentence, Span, Substance
from mixins import mixins
from nlp import nlp
from services.lookup import pmid_casrn_mapping

from .framework import Data, Extractor, Loader, Transformer

COMPONENTS:dict[str,Any] = {}
ID_TYPES = ('pmid', 'pmcid', 'doi')
SVO_KEYS = ('subject', 'verb', 'object')

LoggingMixin = mixins.COMPONENTS[config.d['logging']['mixin']]


def register(cls):
    '''Register a class as a pipeline component.'''
    COMPONENTS[cls.__name__] = cls
    return cls


@register
class MockExtractor(Extractor, LoggingMixin):

    '''Mock extractor.'''

    def __repr__(self):
        return 'mock'

    def extract(self, filepath:Path, *args, **kwargs) -> list[dict]:
        self.info(f'Mock extraction from {filepath}')
        return [
            {
                'title': 'Toxicity of furfuryl alcohol to F344 rats and B6C3F1 mice exposed by inhalation.',
                'abstract': 'Groups of F344 rats and B6C3F1 mice were exposed to furfuryl alcohol vapor for 6 hours per day, 5 days per week for 14 days (0, 16, 31, 63, 125, 250 ppm) or 13 weeks (0, 2, 4, 8, 16, 32 ppm). Reduced survival was observed in the 14-day study at 250 ppm. Final mean body weights of rats and mice exposed to 125 ppm and of female mice exposed to 63 ppm were lower than controls at the end of the 14-day study; there were no significant differences in mean body weight among chemical-exposed and control groups in the 13-week study. Exposure to furfuryl alcohol had no toxicologically significant effect on organ weights in either rats or mice, and did not cause any adverse changes in hematology or serum chemistry parameters evaluated in rates in the 13-week study. Microscopic lesions associated with exposure to furfuryl alcohol were present in the nose of both rats and mice at all exposure concentrations in both the 14-day and 13-week studies. Lesions observed in the 14-day study consisted of inflammation of the nasal turbinates accompanied by necrosis and squamous metaplasia of the respiratory epithelium and necrosis and degeneration of the olfactory epithelium. Similar lesions were observed in both rats and mice in the 13-week study. In addition, squamous metaplasia and goblet cell hyperplasia of the respiratory epithelium, squamous metaplasia of the transitional epithelium and degeneration, hyperplasia and some respiratory metaplasia of the olfactory epithelium were also observed in rats in the 13-week study, and hyaline droplets in the respiratory epithelium and chronic inflammation and respiratory metaplasia in the olfactory epithelium were observed in mice in the 13-week study. In general the nasal passages of mice appeared less sensitive than those of rats at the concentrations used in the 13-week study; a no-observable-effect level was not achieved in either the 14-day or the 13-week study.',
                'pmid': '9250537',
                'relevance_score': 0.999,
                'substances': [
                    {
                        'casrn': '98-00-0',
                        'substance_name': 'Furfuryl alcohol',
                    }
                ]

            },
            {
                'title': 'Formation of DNA adducts in wild-type and transgenic mice expressing human sulfotransferases 1A1 and 1A2 after oral exposure to furfuryl alcohol.',
                'abstract': "Furfuryl alcohol (FFA) is present in many heat-treated foods as a result of its formation via dehydration of pentoses. It is also used legally as a flavouring agent. In an inhalation study conducted in the National Toxicology Program, FFA showed some evidence of carcinogenic activity in rats and mice. FFA was generally negative in conventional genotoxicity assays, which suggests that it may be a non-genotoxic carcinogen. However, it was recently found that FFA is mutagenic in Salmonella strains expressing appropriate sulfotransferases (SULTs), such as human or mouse SULT1A1. The same DNA adducts that were formed by FFA in these strains, mainly N (2)-((furan-2-yl)methyl)-2'-deoxyguanosine (N (2)-MF-dG), were also detected in tissues of FFA-exposed mice and even in human lung specimens. In the present study, a single oral dose of FFA (250 mg/kg body weight) or saline was administered to FVB/N mice and transgenic mice expressing human SULT1A1/1A2 on the FVB/N background. The transgenic mice were used, since human and mouse SULT1A1 substantially differ in substrate specificity and tissue distribution. DNA adducts were studied in liver, kidney, proximal and distal small intestine as well as colon, using isotope-dilution ultra performance liquid chromatography (UPLC-MS/MS). Surprisingly, low levels of adducts that may represent N (2)-MF-dG were detected even in tissues of untreated mice. FFA exposure enhanced the adduct levels in colon and liver, but not in the remaining investigated tissues of wild-type (wt) mice. The situation was similar in transgenic mice, except that N (2)-MF-dG levels were also strongly enhanced in the proximal small intestine. These different results between wt and transgenic mice may be attributed to the fact that human SULT1A1, but not the orthologous mouse enzyme, is strongly expressed in the small intestine.",
                'pmid': '25904584',
                'pmcid': 'PMC4540787',
                'doi': '10.1093/mutage/gev023',
                'relevance_score': 0.999,
                'substances': [
                    {
                        'casrn': '98-00-0',
                        'substance_name': 'Furfuryl alcohol',
                    }
                ]
            }
        ]


@register
class JsonlExtractor(Extractor, LoggingMixin):

    '''JSONL extractor.'''

    def __repr__(self):
        return 'jsonl'

    def extract(self, filepath:Path):
        '''Extract article data from jsonl and add associated substances from pmid-casrn mapping.'''
        self.info(f'Extracting data from {filepath}')
        with open(filepath, 'r') as f:
            for x in f:
                yield json.loads(x)


class GrobidExtractor(Extractor, LoggingMixin):

    '''
    Extract relevant article information from grobid xml output.
    Uses BeautifulSoup with CSS selectors - easier than xpath since we do not need to worry about namespaces.

    Example:
        >>> g = GrobidExtractor()
        >>> g.extract(content=tei)
    '''

    @staticmethod
    def _get_first(soup:BeautifulSoup, selector:str) -> str|None:
        if a := soup.select_one(selector):
            return a.get_text(separator=' ', strip=True)

    def get_title(self, soup:BeautifulSoup) -> str|None:
        selector = 'teiHeader title'
        return self._get_first(soup, selector)

    def get_abstract(self, soup:BeautifulSoup) -> str|None:
        selector = 'teiHeader abstract'
        return self._get_first(soup, selector)

    def get_doi(self, soup:BeautifulSoup) -> str|None:
        selector = 'teiHeader idno[type="DOI"]'
        return self._get_first(soup, selector)

    def get_journal(self, soup:BeautifulSoup) -> str|None:
        selector = 'teiHeader title[type="abbrev"]'
        return self._get_first(soup, selector)

    def get_volume(self, soup:BeautifulSoup) -> str|None:
        selector = 'teiHeader imprint biblScope[unit="volume"]'
        return self._get_first(soup, selector)

    def get_pages(self, soup:BeautifulSoup) -> str|None:
        selector = 'teiHeader imprint biblScope[unit="page"]'
        if a := soup.select_one(selector):
            if start := a.attrs.get('from'):
                if end := a.attrs.get('to'):
                    return f"{start}-{end}"
                else:
                    return start

    def get_year(self, soup:BeautifulSoup) -> str|None:
        selector = 'teiHeader imprint date[type="published"]'
        if a := soup.select_one(selector):
            return a.attrs.get('when').split('-')[0]

    def get_first_author(self, soup:BeautifulSoup) -> str|None:
        selector = 'author > persName'
        if a := soup.select_one(selector):
            initials = [x.text[0] for x in a.select('forename')]
            lastname = a.select_one('surname').text
            return f'{lastname}, {"".join(initials)}'

    def get_reference(self, soup:BeautifulSoup) -> str|None:
        s = '{}{} {}. {}, {}, {}.'
        first_author = self.get_first_author(soup)
        title = self.get_title(soup)
        return s.format(
            f'{first_author} et al. ' if first_author else '',
            f'{title}.' if not title.endswith('.') else title,
            self.get_journal(soup),
            self.get_year(soup),
            self.get_volume(soup),
            self.get_pages(soup)
        )

    def extract(self, content:str) -> dict:
        '''
        Extract relevant article information from grobid xml output.

        Parameters:
            content: xml output from grobid

        Returns:
            dict: extracted article information
        '''
        self.info('Extracting article info from grobid output')
        soup = BeautifulSoup(content, 'xml')
        return dict(
            title = self.get_title(soup),
            abstract = self.get_abstract(soup),
            journal = self.get_journal(soup),
            year = self.get_year(soup),
            volume = self.get_volume(soup),
            pages = self.get_pages(soup),
            first_author = self.get_first_author(soup),
            reference = self.get_reference(soup),
            doi = self.get_doi(soup),
        )


@register
class MockTransformer(Transformer, LoggingMixin):

    '''Mock transformer.'''

    def transform(self, d:dict, *args, **kwargs) -> Data:
        self.info('Applying mock transformer')
        return {}


@register
class NERTransformer(Transformer, LoggingMixin):

    '''NER transformer using custom model.'''

    def sentence_split(self, s:str):
        '''Split title + abstract into sentences using spacy model with sentencizer component.'''
        doc = config.SENTENCIZER_MODEL(s)
        for x in doc.sents:
            yield x.text

    def prep_spans(self, sentence:Sentence) -> list[Span]:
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
            )
            for x in doc.ents
        ]

    def prep_sentences(self, article:Article) -> list[Sentence]:
        '''Prepare Sentence instances from text.'''
        text=f"{article.title} {article.abstract}"
        doc = config.SENTENCIZER_MODEL(text)
        return [
            Sentence(
                meta={'id': get_uuid()},
                text=str(x),
                article_id=article.meta.id,
            )
            for x in doc.sents
        ]

    def prep_identifiers_old(self, d:dict):
        '''Prepare ArticleIdentifier instances.'''
        dis = []
        for t in ID_TYPES:
            if d.get(t):
                if a := ArticleIdentifier.get(id=d.get(t)):
                    dis.append([True, a])
                else:
                    a = ArticleIdentifier(meta={'id': d.get(t)}, identifier_type=t)
                    dis.append([False, a])
        return dis

    def prep_identifiers(self, d:dict):
        '''Prepare ArticleIdentifier instances.'''
        dis = []
        for t in ID_TYPES:
            if d.get(t):
                try:
                    a = ArticleIdentifier.get(id=d.get(t))
                    dis.append([True, a])
                except NotFoundError as _:
                    a = ArticleIdentifier(meta={'id': d.get(t)}, identifier=d.get(t), identifier_type=t)
                    dis.append([False, a])
        return dis

    def prep_article(self, d:dict) -> Article:
        '''Prepare an Article instance.'''
        doc = Article(
            meta={'id': get_uuid()},
            title=d['title'],
            abstract=d['abstract'],
            journal=d.get('journal'),
            year=d.get('year'),
            volume=d.get('volume'),
            pages=d.get('pages'),
            first_author=d.get('first_author'),
            reference=d.get('reference'),
            casrn = d.get('casrn'),
        )
        return doc

    def prep_substances(self, d:dict):
        '''Get Substance instances from DB if they exist, else create them.'''
        substances = []
        for x in d.get('casrn'):
            try:
                Substance.get(id=x)
            except NotFoundError as _:
                substances.append(Substance(meta={'id': x}, casrn=x))
        return substances

    def transform(self, d:dict, threshold:float=0.95) -> Data:
        '''Transform single article meeting relevance score threshold into data model instances.'''
        if d.get('relevance_score') and d.get('relevance_score') >= threshold:
            self.info(f"Applying transformer: pmid={d.get('pmid')}")
            d['casrn'] = [y for y in pmid_casrn_mapping.get(d['pmid'])]
            identifiers = self.prep_identifiers(d=d)
            if any(y[0] for y in identifiers):
                # Skip if document already exists.
                self.info(f'Article already exists: {identifiers}')
                return {}
            article = self.prep_article(d=d)
            sentences = self.prep_sentences(article=article)
            spans = flatten([self.prep_spans(sentence=y) for y in sentences])
            substances = self.prep_substances(d)
            return dict(
                article = article,
                identifiers = identifiers,
                sentences = sentences,
                spans = spans,
                substances = substances,
            )
        return {}


@register
class GenericNERTransformer(NERTransformer):

    def transform(self, d:dict) -> Data:
        '''
        Transform single article into data model instances.

        Parameters:
            d: dictionary containing article info - title and abstract keys must be present

        Returns:
            dictionary of Article, Sentence and Span instances

        Example:
            >>> a = GenericNERTransformer()
            >>> a.transform(d={'title':'<title text>', 'abstract':'<abstract text>'})
        '''
        self.info("Applying transformer...")
        article = self.prep_article(d=d)
        sentences = self.prep_sentences(article=article)
        spans = list(flatten([self.prep_spans(sentence=y) for y in sentences]))
        return dict(
            article = article,
            sentences = sentences,
            spans = spans,
        )


@register
class SVOTransformer(NERTransformer):

    '''SVO transformer.'''

    def prep_spans(self, sentence:Sentence) -> list[Span]:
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
                )
                spans.append(s)
        return spans


@register
class MultiTransformer(NERTransformer):

    '''Multi-NLP model/entity type transformer.'''

    def prep_ner_spans(self, sentence:Sentence) -> list[Span]:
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
            )
            for x in doc.ents
        ]

    def prep_svo_spans(self, sentence:Sentence) -> list[Span]:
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
                )
                spans.append(s)
        return spans

    def prep_spans(self, sentence:Sentence) -> list[Span]:
        '''Prepare all span types using multiple NLP models.'''
        return self.prep_ner_spans(sentence) + self.prep_svo_spans(sentence)


@register
class MockLoader(Loader, LoggingMixin):

    '''Mock loader.'''

    def load(self, data:Data, *args, **kwargs) -> None:
        self.info('Applying mock loader')


@register
class JsonlOutput(Loader, LoggingMixin):

    '''Write data as jsonl to filepath.'''

    def load(self, data:Data, input_filepath:Path) -> None:
        # TODO: test if this works. Is it worthwhile implementing?
        if data:
            output_filepath = config.TMP_PATH / f'{input_filepath.stem}.jsonl'
            self.info(f'Writing data to {output_filepath}')
            with open(output_filepath, 'a') as f:
                f.write(json.dumps(data['document'].to_dict()) + '\n')
            data['session'].close()


@register
class JsonOutput(Loader, LoggingMixin):

    '''Write data as json.'''

    @staticmethod
    def get_dict_with_id(obj:Article|ArticleIdentifier|Sentence|Span|Substance) -> dict:
        a = obj.to_dict()
        if hasattr(obj.meta, 'id'):
            a['id'] = obj.meta.id
        else:
            a['id'] = None
        return a

    def load(self, data:Data) -> str:
        '''
        Output transformed data in json format.

        Parameters:
            data: dictionary of Article, Sentence and Span instances, with ArticleIdentifier and Substance instances optionally also present.

        Returns:
            data in json format

        Example:
            >>> json_str = JsonOutput().load(data=transformed_data)
        '''
        if data:
            self.info('Applying json output loader')
            temp = {}
            for k, v in data.items():
                if isinstance(v, list):
                    temp[k] = [self.get_dict_with_id(obj=x) for x in v]
                else:
                    temp[k] = self.get_dict_with_id(obj=v)
            return json.dumps(temp, indent=2)


@register
class ExcelOutput(Loader, LoggingMixin):

    '''Write data as xlsx.'''

    def load(self, data:Data) -> bytes:
        if data:
            self.info('Loading data into xlsx')
            buffer = BytesIO()
            if isinstance(data, dict):
                df = pd.DataFrame.from_dict(data, orient="index")
            else: 
                df = pd.DataFrame(data)
                
            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                df.to_excel(writer, sheet_name="Articles", index=False)

            return buffer.getvalue()


@register
class DBLoader(Loader, LoggingMixin):

    '''Load data into database.'''

    def load(self, data:Data, *args, **kwargs) -> None:
        if data:
            self.info('Loading data into database')
            a = data['article']
            a.save()
            for _, x in data['identifiers']:
                x.article_id = a.meta.id
                x.save()
            for x in data['sentences']:
                x.save()
            for x in data['spans']:
                x.save()
            for x in data['substances']:
                x.save()


class Parallel(LoggingMixin):

    '''Parallel processing.'''

    @timer
    def process(self, func, data:list, n:int=10) -> list:
        '''Run a function func on a list of data on n processes.'''
        if isinstance(func, partial):
            name = func.func.__name__
        else:
            name = func.__name__
        self.info(f'Running {name} on {n} processes...')
        with multiprocessing.Pool(processes=n) as pool:
            results = pool.map(func, data)
            return results

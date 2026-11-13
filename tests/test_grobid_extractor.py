import json
import os
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from pipeline.implementation import GrobidExtractor


@pytest.fixture
def article_info() -> dict[str, str]:
    fixture_path = Path(os.path.dirname(__file__), 'fixtures')
    filename = 's00204-019-02591-7.json'
    with open(fixture_path / filename, 'r') as f:
        return json.load(f)

@pytest.fixture
def tei() -> str:
    fixture_path = Path(os.path.dirname(__file__), 'fixtures')
    filename = 's00204-019-02591-7.pdf.tei.xml'
    with open(fixture_path / filename, 'r') as f:
        return f.read()

@pytest.fixture
def soup() -> str:
    fixture_path = Path(os.path.dirname(__file__), 'fixtures')
    filename = 's00204-019-02591-7.pdf.tei.xml'
    with open(fixture_path / filename, 'r') as f:
        content = f.read()
    return BeautifulSoup(content, 'xml')


g = GrobidExtractor()


def test_title(article_info, soup):
    assert g.get_title(soup) == article_info['title']

def test_abstract(article_info, soup):
    assert g.get_abstract(soup) == article_info['abstract']

def test_journal(article_info, soup):
    assert g.get_journal(soup) == article_info['journal']

def test_year(article_info, soup):
    assert g.get_year(soup) == article_info['year']

def test_volume(article_info, soup):
    assert g.get_volume(soup) == article_info['volume']

def test_pages(article_info, soup):
    assert g.get_pages(soup) == article_info['pages']

def test_first_author(article_info, soup):
    assert g.get_first_author(soup) == article_info['first_author']

def test_reference(article_info, soup):
    assert g.get_reference(soup) == article_info['reference']

def test_doi(article_info, soup):
    assert g.get_doi(soup) == article_info['doi']

def test_extract(article_info, tei):
    assert g.extract(content=tei) == article_info

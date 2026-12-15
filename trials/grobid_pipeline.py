'''
Trial running pipeline on xml output from grobid with json output.
'''

from pathlib import Path

from pipeline.implementation import GenericNERTransformer, GrobidExtractor, JsonOutput

filepath = Path('/opt/esrab-apps/hades/hades-dev/v0.2/tests/fixtures/s00204-019-02591-7.pdf.tei.xml')
with open(filepath, 'r') as f:
    tei = f.read()

article_info = GrobidExtractor().extract(content=tei)
data = GenericNERTransformer().transform(d=article_info)
json_str = JsonOutput().load(data=data)

print(json_str)

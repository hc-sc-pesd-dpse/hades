import spacy

from common.config import CUSTOM_NER_MODEL_PATH

standard_nlp = spacy.load('en_core_web_lg')
standard_nlp.add_pipe('merge_noun_chunks')

COMPONENTS = dict(
    standard_nlp = standard_nlp,
    custom_nlp = spacy.load(CUSTOM_NER_MODEL_PATH)
)

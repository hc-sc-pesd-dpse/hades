import spacy

from common import config

standard_nlp = spacy.load('en_core_web_lg')
standard_nlp.add_pipe('merge_noun_chunks')

COMPONENTS = dict(
    standard_nlp = standard_nlp,
    custom_nlp = spacy.load(config.CUSTOM_NER_MODEL_PATH)
)

# Configure NLP models.
SENTENCIZER_MODEL = COMPONENTS.get(config.SENTENCER_MODEL_NAME)
NER_MODEL = COMPONENTS.get(config.NER_MODEL_NAME)
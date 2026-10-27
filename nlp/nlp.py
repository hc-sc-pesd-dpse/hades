import spacy
from spacy.tokens import Span

standard_nlp = spacy.load('en_core_web_lg')
standard_nlp.add_pipe('merge_noun_chunks')

COMPONENTS = dict(
    standard_nlp = standard_nlp,
    custom_nlp = spacy.load('/home/ntrefiak/hades2026/model_development/output_r03/model-best')
)



'''
Functions taken from https://github.com/bdmarius/python-knowledge-graph/blob/master/knowledgegraph.py
Use textacy instead.
'''

RELATION_DEPS = {'ROOT', 'adj', 'attr', 'agent', 'amod'}
CONSTRUCTION_DEPS = {'compound', 'prep', 'conj', 'mod'}

def print_token(token):
    print(token.text, '->', token.dep_)

def append_chunk(original, chunk):
    return original + ' ' + chunk

def is_relation_candidate(token:Span) -> bool:
    return any(subs in token.dep_ for subs in RELATION_DEPS)

def is_construction_candidate(token:Span) -> bool:
    return any(subs in token.dep_ for subs in CONSTRUCTION_DEPS)

def process_sro_triples(tokens):
    subject = ''
    object = ''
    relation = ''
    subjectConstruction = ''
    objectConstruction = ''
    for token in tokens:
        print_token(token)
        if 'punct' in token.dep_:
            continue
        if is_relation_candidate(token):
            relation = append_chunk(relation, token.lemma_)
        if is_construction_candidate(token):
            if subjectConstruction:
                subjectConstruction = append_chunk(subjectConstruction, token.text)
            if objectConstruction:
                objectConstruction = append_chunk(objectConstruction, token.text)
        if 'subj' in token.dep_:
            subject = append_chunk(subject, token.text)
            subject = append_chunk(subjectConstruction, subject)
            subjectConstruction = ''
        if 'obj' in token.dep_:
            object = append_chunk(object, token.text)
            object = append_chunk(objectConstruction, object)
            objectConstruction = ''
    print (subject.strip(), ',', relation.strip(), ',', object.strip())
    return (subject.strip(), relation.strip(), object.strip())

def process_sentence(sentence, model):
    tokens = model(sentence)
    return process_sro_triples(tokens)

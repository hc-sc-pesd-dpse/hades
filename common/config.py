'''
Project settings/config.
'''

import tomllib
from pathlib import Path

from mixins import mixins

# Read config from file.
with open('config.toml', 'rb') as f:
    d = tomllib.load(f)

# Configure paths.
DATA_PATH = Path(d['paths']['data'])
INPUT_PATH = Path(d['paths']['input'])
SUBSTANCE_PATH = Path(d['paths']['substances'])
TMP_PATH = Path(d['paths']['tmp'])
CUSTOM_NER_MODEL_PATH = Path(d['paths']['custom_ner_model'])

# Configure logging.
mixins.configure_logging_json(
    level=d['logging']['level'],
    output=d['logging']['output'],
    filepath=Path(d['logging']['filepath'])
)
mixins.correlation_id.set(d['logging']['correlation_id'])

# Configure services.
t = d['services']['db']
ES_URL = f"https://{t['username']}:{t['password']}@{t['host']}:{t['port']}"
ES_INDEX_NAME = t['dbname']

# Configure lookup.
LOOKUP_PATH = Path(d['services']['lookup']['filepath'])

# Configure pipeline.
EXTRACTOR = d['pipeline']['extractor']
TRANSFORMER = d['pipeline']['transformer']
LOADER = d['pipeline']['loader']
EXTRACTOR_PARAMETERS = d['pipeline']['extractor_parameters']
TRANSFORMER_PARAMETERS = d['pipeline']['transformer_parameters']
LOADER_PARAMETERS = d['pipeline']['loader_parameters']

SENTENCER_MODEL_NAME = d['nlp']['sentencizer_model']
NER_MODEL_NAME = d['nlp']['ner_model']

# Configure compute.
COMPUTE_PARAMETERS = d['compute']
COMPUTE_MODE = d['compute']['mode']
if COMPUTE_MODE == 'parallel':
    N_PROCESSES = d['compute']['n_processes']

# Configure CMP Substance Inventory API
CMP_INVENTORY_URL = d["api"]["cmp_inventory"]["base_url"]

# Configure Grobid API
GROBID_URL = d["api"]["grobid"]["base_url"]

# Configure Dash
DASH_BASE_URL = d['dash']['base_url']
DASH_PORT = d['dash']['port']
DASH_DEBUG = d['dash']['debug']

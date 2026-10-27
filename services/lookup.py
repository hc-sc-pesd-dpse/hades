from common import config
from common.utilities import read_json

pmid_casrn_mapping:dict[str,list[str]] = read_json(config.LOOKUP_PATH)

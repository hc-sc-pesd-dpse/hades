from frontend.utils.generic import check_file_exist
from common import config
import requests

LABELS = {"GC": "DSL", "CompTox": "CompTox", "PubChem": "PubChem"}


def get_image_options(casrn: str) -> list:
    if not casrn:
        return 

    options = []
    # Search whether the image of label exists for the substance
    for label, shortname in LABELS.items():
        url = f"{config.CMP_INVENTORY_URL}inventory/{shortname}/casrn/{casrn}/image"

        res = requests.get(url)

        content_type = res.headers.get("Content-Type", "")

        if content_type.startswith("image/"):
            options.append(label)
        elif content_type == "application/json":
            pass
        else:
            raise TypeError("Inventory API returned unexpected type data")
    
    return options

def get_image_path(casrn: str, label: str):
    shortname = LABELS[label]

    asset_path = f"{config.CMP_INVENTORY_URL}inventory/{shortname}/casrn/{casrn}/image"

    return asset_path
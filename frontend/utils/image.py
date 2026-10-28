from frontend.utils.generic import check_file_exist

LABELS = ("GC", "CompTox", "PubChem")


def get_image_options(casrn: str) -> list:
    if not casrn:
        return 

    options = []
    # Search whether the image of label exists for the substance
    for label in LABELS:
        asset_path = f'img/{casrn}_{label.lower()}.png'
        file_path = f'./assets/{asset_path}'
        if check_file_exist(file_path):
            options.append(label)

    print(len(options))

    return options

def get_image_path(casrn: str, label: str):

    asset_path = f"img/{casrn}_{label.lower()}.png"

    return asset_path
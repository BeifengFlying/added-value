from pathlib import Path

images_dirpath = Path(__file__).parent / "images"

palette_filepath = images_dirpath / "palette.svg"


def image_filepath(filename):
    return images_dirpath / filename

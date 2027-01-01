import os
import re
from pathlib import Path


def rename_file(input_file, new_name):
    source = Path(input_file)

    if not source.is_file():
        raise FileNotFoundError("Input file not found")

    new_name = str(new_name).strip()
    new_name = re.sub(r'[\\/:*?"<>|]', "_", new_name)
    new_name = new_name.strip(" .")

    if not new_name:
        raise ValueError("Invalid filename")

    if len(new_name) > 200:
        raise ValueError("Filename is too long")

    extension = source.suffix

    if not new_name.lower().endswith(extension.lower()):
        new_name += extension

    output_file = source.with_name(new_name)

    if output_file.resolve() == source.resolve():
        return str(source)

    if output_file.exists():
        raise FileExistsError("File already exists")

    os.rename(source, output_file)

    return str(output_file)

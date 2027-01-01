import os
import re


def rename_file(input_file, new_name):
    folder = os.path.dirname(input_file)

    # Remove unsafe filename characters
    new_name = re.sub(r'[\\/:*?"<>|]', "_", new_name)
    new_name = new_name.strip()

    if not new_name:
        raise ValueError("Invalid filename")

    extension = os.path.splitext(input_file)[1]
    if not new_name.lower().endswith(extension.lower()):
        new_name += extension

    output_file = os.path.join(folder, new_name)

    if os.path.exists(output_file):
        raise FileExistsError("File already exists")

    os.rename(input_file, output_file)
    return output_file

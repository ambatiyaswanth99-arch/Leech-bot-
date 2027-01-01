import zipfile
from pathlib import Path


def extract_zip(file_path):
    source = Path(file_path)
    output = Path("downloads/extracted")
    output.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(source) as archive:
        for item in archive.infolist():
            target = (output / item.filename).resolve()

            if not target.is_relative_to(output.resolve()):
                raise ValueError("Unsafe archive path")

        archive.extractall(output)

    return str(output)

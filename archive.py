import zipfile
import uuid
from pathlib import Path

DOWNLOAD_DIR = Path("downloads")
MAX_FILES = 5000
MAX_UNCOMPRESSED_SIZE = 2 * 1024 * 1024 * 1024


def extract_zip(file_path):
    source = Path(file_path)

    if not source.is_file():
        raise FileNotFoundError("ZIP file not found")

    output = DOWNLOAD_DIR / "extracted" / uuid.uuid4().hex
    output.mkdir(parents=True, exist_ok=True)

    try:
        with zipfile.ZipFile(source, "r") as archive:
            items = archive.infolist()

            if len(items) > MAX_FILES:
                raise ValueError("ZIP contains too many files")

            total_size = sum(item.file_size for item in items)

            if total_size > MAX_UNCOMPRESSED_SIZE:
                raise ValueError("ZIP is too large to extract")

            for item in items:
                target = (output / item.filename).resolve()

                if not target.is_relative_to(output.resolve()):
                    raise ValueError("Unsafe ZIP path detected")

            archive.extractall(output)

    except zipfile.BadZipFile:
        raise ValueError("Invalid or corrupted ZIP file")

    return str(output)

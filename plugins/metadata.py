import subprocess
from pathlib import Path

ALLOWED_FIELDS = [
    "title",
    "artist",
    "album",
    "author",
    "genre",
    "date",
    "comment",
    "language"
]


def set_all_metadata(input_file, output_file, metadata):
    if not Path(input_file).is_file():
        raise FileNotFoundError("Input media file not found")

    if not isinstance(metadata, dict):
        raise ValueError("Metadata must be a dictionary")

    command = [
        "ffmpeg",
        "-y",
        "-i", str(input_file),
        "-map", "0",
        "-c", "copy",
        "-map_metadata", "0"
    ]

    for field in ALLOWED_FIELDS:
        value = metadata.get(field)

        if value is not None and str(value).strip():
            command.extend([
                "-metadata",
                f"{field}={str(value)}"
            ])

    command.append(str(output_file))

    subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True
    )

    return str(output_file)

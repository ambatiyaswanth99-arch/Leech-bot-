import subprocess

ALLOWED_FIELDS = [
    "title", "artist", "album", "author",
    "genre", "date", "comment", "language"
]


def set_all_metadata(input_file, output_file, metadata):
    command = [
        "ffmpeg", "-y",
        "-i", input_file,
        "-map", "0",
        "-c", "copy"
    ]

    for field in ALLOWED_FIELDS:
        value = metadata.get(field)
        if value is not None:
            command.extend(["-metadata", f"{field}={value}"])

    command.append(output_file)
    subprocess.run(command, check=True)

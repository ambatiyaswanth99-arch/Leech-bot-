import subprocess


def set_all_metadata(input_file, output_file, metadata):
    command = [
        "ffmpeg",
        "-y",
        "-i", input_file,
        "-map", "0",
        "-c", "copy"
    ]

    allowed_fields = [
        "title",
        "artist",
        "album",
        "author",
        "genre",
        "date",
        "comment",
        "language"
    ]

    for field in allowed_fields:
        value = metadata.get(field)

        if value:
            command.extend(["-metadata", f"{field}={value}"])

    command.append(output_file)

    subprocess.run(command, check=True)

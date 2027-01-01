import json
import subprocess


def get_streams(file_path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_streams",
            "-of", "json",
            file_path
        ],
        capture_output=True,
        text=True,
        check=True
    )

    return json.loads(result.stdout).get("streams", [])


def get_audio_tracks(file_path):
    tracks = []

    for stream in get_streams(file_path):
        if stream.get("codec_type") == "audio":
            tags = stream.get("tags", {})

            tracks.append({
                "position": len(tracks) + 1,
                "index": stream["index"],
                "language": tags.get("language", "Unknown"),
                "title": tags.get("title", "Audio"),
                "codec": stream.get("codec_name", "Unknown")
            })

    return tracks


def process_audio(
    input_file,
    output_file,
    remove_indices=None,
    audio_order=None
):
    streams = get_streams(input_file)

    audio_streams = [
        s for s in streams
        if s.get("codec_type") == "audio"
    ]

    audio_indices = [s["index"] for s in audio_streams]

    if remove_indices is not None:
        if not set(remove_indices).issubset(audio_indices):
            raise ValueError("Invalid audio stream index")

        remaining = [
            i for i in audio_indices
            if i not in remove_indices
        ]

        if not remaining:
            raise ValueError("At least one audio track must remain")

        audio_indices = remaining

    if audio_order is not None:
        if (
            len(audio_order) != len(audio_indices)
            or set(audio_order) != set(audio_indices)
        ):
            raise ValueError("Invalid audio order")

        audio_indices = audio_order

    command = ["ffmpeg", "-y", "-i", input_file]

    # Preserve non-audio streams.
    for stream in streams:
        if stream.get("codec_type") != "audio":
            command.extend(["-map", f"0:{stream['index']}"])

    # Add audio streams in requested order.
    for index in audio_indices:
        command.extend(["-map", f"0:{index}"])

    command.extend(["-map_metadata", "0", "-c", "copy", output_file])

    subprocess.run(command, check=True)


def remove_audio_tracks(input_file, output_file, remove_indices):
    process_audio(
        input_file,
        output_file,
        remove_indices=remove_indices
    )


def reorder_audio_tracks(input_file, output_file, audio_indices):
    process_audio(
        input_file,
        output_file,
        audio_order=audio_indices
    )

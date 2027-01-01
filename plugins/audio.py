import json
import subprocess


def get_audio_tracks(file_path):
    command = [
        "ffprobe",
        "-v", "error",
        "-show_streams",
        "-of", "json",
        file_path
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    data = json.loads(result.stdout)
    tracks = []

    for position, stream in enumerate(
        data.get("streams", [])
    ):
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


def remove_audio_tracks(input_file, output_file, remove_indices):
    command = [
        "ffmpeg", "-y",
        "-i", input_file
    ]

    for index in range(100):
        if index not in remove_indices:
            command.extend(["-map", f"0:{index}"])

    command.extend([
        "-c", "copy",
        output_file
    ])

    subprocess.run(command, check=True)


def reorder_audio_tracks(input_file, output_file, audio_indices):
    command = [
        "ffmpeg", "-y",
        "-i", input_file
    ]

    command.extend(["-map", "0:v?"])

    for index in audio_indices:
        command.extend(["-map", f"0:{index}"])

    command.extend([
        "-map", "0:s?",
        "-c", "copy",
        output_file
    ])

    subprocess.run(command, check=True)

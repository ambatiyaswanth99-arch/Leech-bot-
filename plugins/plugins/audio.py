import subprocess


def get_audio_tracks(file_path):
    """Detect audio tracks in a media file."""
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

    import json
    data = json.loads(result.stdout)

    tracks = []

    for stream in data.get("streams", []):
        if stream.get("codec_type") == "audio":
            tracks.append({
                "index": stream.get("index"),
                "language": stream.get("tags", {}).get("language", "Unknown"),
                "title": stream.get("tags", {}).get("title", "Audio"),
                "codec": stream.get("codec_name", "Unknown"),
            })

    return tracks

import subprocess
from pathlib import Path


def add_video_text_watermark(input_file, output_file, text):
    if not Path(input_file).is_file():
        raise FileNotFoundError("Input video not found")

    if not text or not text.strip():
        raise ValueError("Watermark text cannot be empty")

    escaped_text = (
        text.replace("\\", r"\\")
        .replace(":", r"\:")
        .replace("'", r"\'")
        .replace("%", r"\%")
    )

    command = [
        "ffmpeg", "-y",
        "-i", input_file,
        "-vf",
        (
            f"drawtext=text='{escaped_text}'"
            ":x=w-tw-20:y=h-th-20"
            ":fontsize=24:fontcolor=white"
            ":shadowcolor=black:shadowx=2:shadowy=2"
        ),
        "-c:a", "copy",
        output_file
    ]

    subprocess.run(command, check=True)


def add_video_logo(input_file, logo_file, output_file):
    if not Path(input_file).is_file():
        raise FileNotFoundError("Input video not found")

    if not Path(logo_file).is_file():
        raise FileNotFoundError("Logo file not found")

    command = [
        "ffmpeg", "-y",
        "-i", input_file,
        "-i", logo_file,
        "-filter_complex",
        "[1:v]scale=150:-1[logo];[0:v][logo]overlay=W-w-20:H-h-20",
        "-c:a", "copy",
        output_file
    ]

    subprocess.run(command, check=True)

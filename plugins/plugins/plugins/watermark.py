import subprocess


def add_video_watermark(input_file, output_file, watermark_text):
    command = [
        "ffmpeg",
        "-y",
        "-i", input_file,
        "-vf",
        f"drawtext=text='{watermark_text}':x=w-tw-20:y=h-th-20:fontsize=24:fontcolor=white@0.7",
        "-c:a", "copy",
        output_file
    ]

    subprocess.run(command, check=True)


def add_image_watermark(input_file, logo_file, output_file):
    command = [
        "ffmpeg",
        "-y",
        "-i", input_file,
        "-i", logo_file,
        "-filter_complex",
        "overlay=W-w-20:H-h-20",
        "-c:a", "copy",
        output_file
    ]

    subprocess.run(command, check=True)

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path


def add_thumbnail_watermark(
    input_file,
    output_file,
    text,
    opacity=160
):
    if not Path(input_file).is_file():
        raise FileNotFoundError("Thumbnail not found")

    if not text or not text.strip():
        raise ValueError("Watermark text cannot be empty")

    opacity = max(0, min(255, int(opacity)))

    image = Image.open(input_file).convert("RGBA")

    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            max(18, image.width // 25)
        )
    except OSError:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)

    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = max(10, image.width - text_width - 20)
    y = max(10, image.height - text_height - 20)

    draw.text(
        (x, y),
        text,
        font=font,
        fill=(255, 255, 255, opacity),
        stroke_width=1,
        stroke_fill=(0, 0, 0, opacity)
    )

    result = Image.alpha_composite(image, overlay)
    result.convert("RGB").save(output_file, quality=95)

    return output_file

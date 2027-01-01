from PIL import Image, ImageDraw, ImageFont


def add_thumbnail_watermark(
    input_file,
    output_file,
    watermark_text,
    opacity=160
):
    image = Image.open(input_file).convert("RGBA")

    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), watermark_text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = image.width - text_width - 20
    y = image.height - text_height - 20

    draw.text(
        (x, y),
        watermark_text,
        font=font,
        fill=(255, 255, 255, opacity)
    )

    result = Image.alpha_composite(image, overlay)
    result.convert("RGB").save(output_file, quality=95)

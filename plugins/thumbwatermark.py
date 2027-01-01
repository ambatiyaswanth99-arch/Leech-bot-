from PIL import Image, ImageDraw, ImageFont


def add_thumbnail_watermark(input_file, output_file, text, opacity=160):
    image = Image.open(input_file).convert("RGBA")
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), text, font=font)

    x = image.width - (bbox[2] - bbox[0]) - 20
    y = image.height - (bbox[3] - bbox[1]) - 20

    draw.text(
        (x, y), text, font=font,
        fill=(255, 255, 255, opacity)
    )

    result = Image.alpha_composite(image, overlay)
    result.convert("RGB").save(output_file, quality=95)

"""Draws vocolet.ico with every bar on whole pixels at each size. Needs Pillow; only run to change the icon."""
from PIL import Image, ImageDraw

SIZES = (16, 20, 24, 30, 32, 36, 40, 48, 60, 64, 72, 96, 256)
BARS = ((15, 27), (22, 40), (32, 51), (22, 40), (15, 27))  # top and bottom on a 64 grid, caps included
SS = 8  # supersampling, for smooth corners


def draw(n):
    width = max(1, round(n * 8 / 64))
    gap = max(1, round(n * 2.5 / 64))
    left = (n - 5 * width - 4 * gap) // 2
    big = n * SS

    # Blue to purple, corner to corner, inside a rounded square.
    ramp = Image.new("RGB", (2, 2))
    ramp.putdata([(47, 139, 255), (85, 101, 241), (85, 101, 241), (123, 63, 228)])
    square = Image.new("L", (big, big), 0)
    ImageDraw.Draw(square).rounded_rectangle((0, 0, big - 1, big - 1), radius=big * 14 // 64, fill=255)
    image = Image.new("RGBA", (big, big))
    image.paste(ramp.resize((big, big), Image.BILINEAR), mask=square)

    pen = ImageDraw.Draw(image)
    for i, (top, bottom) in enumerate(BARS):
        x = (left + i * (width + gap)) * SS
        y0, y1 = round((top - 4) * n / 64) * SS, round((bottom + 4) * n / 64) * SS
        pen.rounded_rectangle((x, y0, x + width * SS - 1, y1 - 1), radius=width * SS // 2, fill="white")
    return image.resize((n, n), Image.BOX)


if __name__ == "__main__":
    frames = [draw(n) for n in SIZES]
    frames[-1].save("vocolet.ico", sizes=[(n, n) for n in SIZES], append_images=frames[:-1])

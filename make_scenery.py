"""Redraw the pictures in images/ (buildings, auto rickshaw) and scenery.add.xml.

Only needed if you want to change the scenery (python -m pip install pillow).
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PX = 40            # drawing pixels per metre
HEIGHT = 8.4       # metres each building takes up on the map
OUTLINE = (45, 35, 30)

# name, width in metres, wall colour, sign colour, sign text colour
SHOPS = [
    ("KIRANA STORE", 15, (242, 196, 109), (176, 42, 36), "white"),
    ("CHAI CORNER", 12, (130, 190, 170), (92, 52, 28), (255, 225, 150)),
    ("MEDICAL", 13, (232, 232, 222), (20, 130, 70), "white"),
    ("SWEET MART", 16, (233, 150, 160), (120, 25, 90), (255, 230, 90)),
    ("MOBILE SHOP", 14, (140, 175, 225), (25, 55, 140), "white"),
    ("SAREE CENTRE", 17, (200, 165, 215), (140, 20, 60), (255, 220, 120)),
    ("UDUPI HOTEL", 16, (245, 225, 160), (30, 100, 50), (255, 240, 200)),
]
# width in metres, wall colour, roof style
HOUSES = [
    (13, (226, 135, 100), "tiles"),
    (16, (238, 213, 160), "terrace"),
    (11, (150, 200, 210), "terrace"),
    (15, (214, 170, 190), "tiles"),
    (18, (185, 205, 150), "terrace"),
]


def shade(color, factor):
    return tuple(min(255, int(c * factor)) for c in color)


def box(d, x0, y0, x1, y1, fill, outline=OUTLINE, width=3):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)


def window(d, x, y, w, h, frame):
    box(d, x, y, x + w, y + h, (70, 110, 150), frame, 5)
    d.line([x + w // 2, y, x + w // 2, y + h], fill=frame, width=4)
    d.line([x + 8, y + h - 12, x + w // 3, y + 8], fill=(170, 210, 235), width=4)
    box(d, x - 6, y + h, x + w + 6, y + h + 9, shade(frame, 0.8))


def water_tank(d, x, y, r):
    d.ellipse([x - r + 8, y - r + 8, x + r + 8, y + r + 8], fill=(0, 0, 0, 70))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(35, 35, 40), outline=(10, 10, 10), width=3)
    d.ellipse([x - r * 0.65, y - r * 0.65, x + r * 0.65, y + r * 0.65], outline=(90, 90, 100), width=4)
    d.ellipse([x - r * 0.2, y - r * 0.2, x + r * 0.2, y + r * 0.2], fill=(110, 110, 120))


def terrace(d, rng, w, bottom, wall):
    box(d, 0, 0, w - 1, bottom, shade(wall, 0.8))                 # parapet
    box(d, 16, 14, w - 17, bottom - 14, (188, 180, 168))          # floor
    stair = rng.randint(130, max(130, w - 360))
    box(d, stair, 26, stair + 110, bottom - 30, shade(wall, 1.08))  # staircase room
    box(d, stair + 40, bottom - 76, stair + 72, bottom - 30, (95, 62, 40))
    tank_x = stair + 155
    water_tank(d, tank_x, 66, 38)
    free = w - 108
    if rng.random() < 0.5:                                        # solar panels
        for i in range(2):
            box(d, free + i * 46, 34, free + 40 + i * 46, 104, (30, 60, 120), (200, 205, 215))
            d.line([free + i * 46, 69, free + 40 + i * 46, 69], fill=(200, 205, 215), width=2)
    else:                                                         # washing line
        d.line([free - 6, 62, free + 96, 62], fill=OUTLINE, width=3)
        for i, c in enumerate([(220, 60, 60), (250, 250, 250), (60, 130, 220), (245, 200, 40)]):
            box(d, free + i * 24, 62, free + i * 24 + 19, 94 + (i % 2) * 12, c, width=2)
    for i in range(3):                                            # flower pots
        x = 30 + i * 30
        d.ellipse([x, bottom - 40, x + 24, bottom - 16], fill=(180, 90, 50))
        d.ellipse([x - 2, bottom - 52, x + 26, bottom - 28], fill=(50, 140, 60))


def tiled_roof(d, w, bottom):
    red = (185, 75, 50)
    box(d, 0, 0, w - 1, bottom, red)
    for y in range(12, bottom, 18):
        d.line([4, y, w - 5, y], fill=shade(red, 0.75), width=4)
    for row, y in enumerate(range(0, bottom - 10, 18)):
        for x in range(14 + (row % 2) * 12, w - 8, 24):
            d.line([x, y + 2, x, y + 14], fill=shade(red, 1.2), width=3)
    box(d, 0, bottom // 2 - 9, w - 1, bottom // 2 + 6, shade(red, 0.65))  # ridge


def shop(rng, name, width, wall, sign, ink):
    w, h = width * PX, int(HEIGHT * PX)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    roof = 150
    terrace(d, rng, w, roof, wall)
    box(d, 0, roof, w - 1, h - 1, wall)

    box(d, 14, roof + 10, w - 15, roof + 62, sign, (250, 240, 210), 4)
    size = 46
    while True:
        font = ImageFont.truetype("arialbd.ttf", size)
        if d.textlength(name, font=font) <= w - 56 or size <= 20:
            break
        size -= 2
    d.text((w / 2, roof + 36), name, font=font, fill=ink, anchor="mm")

    top, edge = roof + 68, roof + 104                             # striped awning
    stripes = max(6, (w - 20) // 40)
    step = (w - 20) / stripes
    for i in range(stripes):
        x = 10 + i * step
        c = sign if i % 2 == 0 else (248, 244, 230)
        d.polygon([(x, top), (x + step, top), (x + step, edge), (x, edge)], fill=c)
        d.pieslice([x, edge - 10, x + step, edge + 12], 0, 180, fill=c)

    open_w = int(w * 0.56)
    box(d, 24, edge + 12, 24 + open_w, h - 1, (66, 45, 35))       # open shop front
    for row, y in enumerate((edge + 30, edge + 56)):              # shelves of goods
        for x in range(34, 14 + open_w, 22):
            box(d, x, y, x + 15, y + 18, rng.choice(
                [(230, 80, 60), (250, 205, 60), (90, 180, 90), (80, 150, 230), (240, 240, 240)]), width=1)
    box(d, 24, h - 34, 24 + open_w, h - 1, shade(wall, 0.65))     # counter
    door = 40 + open_w
    box(d, door, edge + 12, w - 24, h - 1, (150, 155, 165))       # shutter
    for y in range(edge + 24, h - 4, 12):
        d.line([door + 4, y, w - 28, y], fill=(105, 110, 120), width=3)
    return img


def house(rng, width, wall, style):
    w, h = width * PX, int(HEIGHT * PX)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    roof = 160
    if style == "tiles":
        tiled_roof(d, w, roof)
    else:
        terrace(d, rng, w, roof, wall)
    box(d, 0, roof, w - 1, h - 1, wall)
    box(d, 0, roof, w - 1, roof + 12, shade(wall, 0.75))

    frame = (245, 240, 225)
    count = max(3, width // 4)
    step = w / count
    door = rng.randrange(count)
    for i in range(count):
        x = int(i * step + step / 2 - 38)
        window(d, x, roof + 30, 76, 56, frame)
        box(d, x - 16, roof + 92, x + 92, roof + 100, shade(wall, 0.6))  # balcony rail
        for bar in range(x - 12, x + 92, 14):
            d.line([bar, roof + 100, bar, roof + 116], fill=OUTLINE, width=3)
        d.line([x - 16, roof + 116, x + 92, roof + 116], fill=OUTLINE, width=4)
        if i == door:
            box(d, x + 8, roof + 126, x + 68, h - 1, (110, 68, 40))
            d.ellipse([x + 52, roof + 148, x + 60, roof + 156], fill=(240, 200, 80))
        else:
            window(d, x, roof + 130, 76, 34, frame)
    return img


def auto_rickshaw():
    """Top view of an auto rickshaw, drawn nose up and then turned over for sumo-gui."""
    img = Image.new("RGBA", (280, 540), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    black, green, yellow = (20, 20, 20), (25, 135, 70), (255, 204, 0)
    d.rounded_rectangle([116, 2, 164, 110], 20, fill=black)                 # front wheel
    for x in (0, 232):                                                      # rear wheels
        d.rounded_rectangle([x, 370, x + 47, 500], 18, fill=black)
    body = [(92, 30), (188, 30), (232, 130), (258, 200), (258, 515), (235, 537),
            (45, 537), (22, 515), (22, 200), (48, 130)]
    d.polygon(body, fill=green)
    d.line(body + body[:1], fill=black, width=12, joint="curve")
    d.ellipse([116, 40, 164, 82], fill=(255, 250, 210), outline=black, width=7)  # headlight
    for x0, x1 in ((4, 52), (276, 228)):                                    # mirrors
        d.line([x1, 160, x0, 132], fill=black, width=12)
        left = x0 if x0 < 140 else x0 - 22
        d.ellipse([left, 116, left + 22, 148], fill=black)
    d.polygon([(72, 112), (208, 112), (236, 196), (44, 196)], fill=(150, 205, 235), outline=black, width=9)
    d.line([104, 182, 150, 126], fill=(235, 250, 255), width=10)            # glass shine
    d.rounded_rectangle([34, 196, 246, 476], 40, fill=yellow, outline=black, width=10)  # hood
    for y in (262, 336, 410):
        d.line([46, y, 234, y], fill=(200, 150, 0), width=8)
    d.rectangle([60, 492, 220, 520], fill=black)                            # rear panel
    for x in (40, 214):
        d.rectangle([x, 490, x + 26, 522], fill=(225, 30, 30))              # tail lights
    return img


def save_images():
    folder = HERE / "images"
    folder.mkdir(exist_ok=True)
    rng = random.Random(11)
    auto_rickshaw().transpose(Image.FLIP_TOP_BOTTOM).resize((128, 256), Image.LANCZOS).save(folder / "auto.png")
    shops, houses = [], []
    for i, spec in enumerate(SHOPS):
        name = f"shop{i + 1}.png"
        shop(rng, *spec).resize((512, 256), Image.LANCZOS).save(folder / name)
        shops.append((name, spec[1]))
    for i, spec in enumerate(HOUSES):
        name = f"house{i + 1}.png"
        house(rng, *spec).resize((512, 256), Image.LANCZOS).save(folder / name)
        houses.append((name, spec[0]))
    return shops, houses


def save_scenery(shops, houses):
    rng = random.Random(7)
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!-- Made by make_scenery.py. Road edges are at y = 8 and -8, the divider is y = -1 to 1. -->',
           '<additional>']

    def poly(pid, color, points, layer):
        shape = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        out.append(f'    <poly id="{pid}" color="{color}" fill="true" layer="{layer}" shape="{shape}"/>')

    def rect(pid, color, x0, y0, x1, y1, layer):
        poly(pid, color, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], layer)

    def circle(pid, color, cx, cy, r, layer):
        poly(pid, color, [(cx + r * math.cos(a * math.pi / 8), cy + r * math.sin(a * math.pi / 8))
                          for a in range(17)], layer)

    out.append("    <!-- Footpaths -->")
    rect("footpath_top", "190,160,140", -150, 8.1, 150, 11, -3)
    rect("footpath_bottom", "190,160,140", -150, -11, 150, -8.1, -3)

    out.append("    <!-- Paved ground in front of the buildings -->")
    rect("yard_top", "150,140,125", -150, 14.4, 150, 24, -3)
    rect("yard_bottom", "150,140,125", -150, -24, 150, -14.4, -3)

    out.append("    <!-- Divider with yellow and black kerb blocks -->")
    rect("divider", "110,110,110", -150, -0.9, 150, 0.9, 1)
    for i in range(150):
        x = -150 + 2 * i
        rect(f"kerb{i}", "255,210,0" if i % 2 == 0 else "20,20,20", x, -0.4, x + 2, 0.4, 2)

    out.append("    <!-- Trees -->")
    for side, y in (("top", 12.7), ("bottom", -12.7)):
        for i, x in enumerate(range(-144, 150, 16)):
            cx = x + rng.uniform(-2, 2)
            circle(f"tree_{side}{i}", "30,100,40", cx, y, 1.6, 1)
            circle(f"leaves_{side}{i}", "55,140,55", cx - 0.35, y + 0.35, 1.05, 2)
            circle(f"shine_{side}{i}", "95,170,70", cx - 0.6, y + 0.6, 0.45, 3)

    out.append("    <!-- Shops on the top side, houses on the bottom side -->")
    for side, y, pictures in (("top", 19.0, shops), ("bottom", -19.0, houses)):
        x, i = -150.0, 0
        while True:
            name, width = pictures[i % len(pictures)]
            if x + width > 150:
                break
            out.append(f'    <poi id="building_{side}{i}" x="{x + width / 2:.2f}" y="{y}" layer="1" '
                       f'imgFile="images/{name}" width="{width}" height="{HEIGHT}"/>')
            x += width + rng.uniform(0.8, 2.2)
            i += 1

    out.append("</additional>")
    (HERE / "scenery.add.xml").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    save_scenery(*save_images())

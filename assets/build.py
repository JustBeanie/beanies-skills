# SPDX-License-Identifier: MIT
"""Draw the Beanie's Skills artwork: a knit beanie on a summit, under a golden moon.

    python assets/build.py [FONT]

Writes the layers of the docs site's banner to docs/images/: sky, range, foothills and summit. It also
writes card.jpg there, the README header at the size that links shared elsewhere show.
With FONT, Inter's variable font file (https://rsms.me/inter/), it also writes to assets/:
beanies-skills.webp (the README header) and beanies-skills-avatar.png (512 x 512).

Needs Pillow and NumPy; nothing else in this repository does. summit.webp is the landscape of the Volcano
Hybrid header, before its title was added, and ridges.webp is the same landscape without the summit.
The hat is knitted here, stitch by stitch, and hides the device that stands on the rock there.
"""

import math
import random
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent
SITE = OUT.parent / "docs" / "images"
S = 2  # draw this much larger, then shrink for smooth edges
IVORY, GOLD = (253, 240, 220), (255, 190, 62)
YARN = {".": (30, 84, 106), "o": (250, 236, 212), "y": (255, 186, 60), "r": (226, 74, 40)}

# Knitted into the hat, 9 stitches wide and 10 rows high: ways of working, as pictures.
MOTIFS = {
    "pencil": ('......rr.', '.....rrrr', '....yyrr.', '...yyyy..', '..yyyy...', '.yyyy....', 'oyyy.....', 'ooy......', 'ooo......', '.........'),
    "bolt": ('....yyyy.', '...yyyy..', '..yyyy...', '.yyyy....', '.yyyyyyy.', '....yyy..', '...yyy...', '..yyy....', '..yy.....', '.y.......'),
    "bug": ('y.......y', '.y.ooo.y.', '..ooooo..', 'yyyyoyyyy', '..yyoyy..', 'yyyyoyyyy', '..yyoyy..', 'yyyyoyyyy', '..yyoyy..', '.y..y..y.'),
}


@lru_cache(maxsize=None)
def stitch(width, height, color, light=100):
    """One knit stitch: two twisted strands that meet at the bottom. light is a percentage."""
    w, h = width, round(height * 1.42)
    y, x = np.mgrid[0:h, 0:w].astype(float)
    x, y = (x + 0.5 - w / 2) / w, (y + 0.5) / height
    rgb, alpha = np.zeros((h, w, 3)), np.zeros((h, w))
    for side in (-1, 1):
        x0, y0, x1, y1 = side * 0.30, 0.20, side * 0.13, 1.16  # the strand's ends
        ax, ay = x1 - x0, y1 - y0
        t = np.clip(((x - x0) * ax + (y - y0) * ay) / (ax * ax + ay * ay), 0, 1)
        dx, dy = x - (x0 + t * ax), y - (y0 + t * ay)
        reach = 0.215 * (0.72 + 0.28 * np.sin(math.pi * np.clip(t * 0.9 + 0.12, 0, 1)))
        away = np.hypot(dx, dy * 0.8) / reach
        inside = np.clip((1 - away) * reach * w / 1.1, 0, 1)
        round_ = np.sqrt(np.clip(1 - away ** 2, 0, 1))
        twist = 0.5 + 0.5 * np.sin((t * 3.1 + side * dx / reach * 0.42) * 2 * math.pi)
        shade = (0.56 + 0.44 * round_ - 0.16 * dx / reach) * (0.88 + 0.17 * twist) * light / 100
        tint = np.clip(np.array(color)[None, None] * shade[..., None] + 26 * (round_ ** 6 * twist)[..., None], 0, 255)
        take = inside[..., None]
        rgb = rgb * (1 - take) + tint * take
        alpha = np.maximum(alpha, inside)
    return Image.fromarray(np.dstack([rgb, alpha * 255]).astype("uint8"), "RGBA")


def dim(color, amount):
    return tuple(round(v * amount) for v in color)


def pompom(img, cx, cy, radius, color, seed=7):
    draw, rng = ImageDraw.Draw(img), random.Random(seed)
    draw.ellipse([cx - radius * 0.8, cy - radius * 0.8, cx + radius * 0.8, cy + radius * 0.8], fill=dim(color, 0.8))
    tufts = []
    for _ in range(3400):
        angle, far = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random())
        tufts.append((far, angle, rng.uniform(0.8, 1.12)))
    for far, angle, jitter in sorted(tufts, reverse=True):
        x, y = cx + math.cos(angle) * far * radius * 0.86, cy + math.sin(angle) * far * radius * 0.86
        lit = 0.66 + 0.42 * (1 - far) - 0.30 * math.sin(angle) * far - 0.12 * math.cos(angle) * far
        reach = radius * 0.2
        draw.line([(x, y), (x + math.cos(angle) * reach, y + math.sin(angle) * reach)],
                  fill=tuple(min(255, v) for v in dim(color, lit * jitter)), width=2 * S)


def pattern():
    """The hat's rows of yarn, top to bottom: 47 stitches across."""
    cols = 47
    rows = [["."] * cols for _ in range(34)]

    def fill(row, marks):
        rows[row] = [marks[c % len(marks)] for c in range(cols)]

    fill(9, "yo"), fill(11, "ooo.")
    fill(12, "o.o."), fill(29, "o.o."), fill(30, "ooo."), fill(32, "oy")
    for i, name in enumerate(("pencil", "bolt", "bug")):
        for r, row in enumerate(MOTIFS[name]):
            for c, mark in enumerate(row):
                if mark != ".":
                    rows[16 + r][6 + i * 13 + c] = mark
    return rows


def hat(width):
    """The beanie on a clear square, `width` pixels wide at the cuff, centered."""
    size = round(width * 1.3) * S
    unit = width * S / 650
    cx, top, brim, cuff_end = size // 2, round(196 * unit), round(572 * unit), round(752 * unit)
    img = Image.new("RGBA", (size, size))
    rows = pattern()
    cols, h = len(rows[0]), math.ceil((brim - top) / len(rows))
    outer = 306 * unit

    def half(y):
        t = min(1, max(0, (y - top + 3 * unit) / (brim - top)))
        return outer * (1 - (1 - t) ** 2.5) ** 0.5

    outline = [(cx - half(y), y) for y in range(top, brim + 2 * h)]
    outline += [(2 * cx - x, y) for x, y in reversed(outline)]
    dome = Image.new("RGBA", img.size)
    ImageDraw.Draw(dome).polygon(outline, fill=dim(YARN["."], 0.3))
    for r, row in enumerate(rows):
        wide = half(top + (r + 1) * h)
        narrow = max(4, round(wide * 2 / cols))
        for c, yarn in enumerate(row):
            u = (c - (cols - 1) / 2) / (cols / 2)
            light = round((100 - 52 * abs(u) ** 2.2) / 3) * 3
            dome.alpha_composite(stitch(narrow + 2 * S, h, YARN[yarn], light), (round(cx + u * wide - narrow / 2) - S, top + r * h))
    shape = Image.new("L", img.size, 0)
    ImageDraw.Draw(shape).polygon(outline, fill=255)
    img.paste(dome, (0, 0), shape)
    ribs, rib_rows = 23, 9
    rib, rh = 650 * unit / ribs, (cuff_end - brim) / rib_rows
    cuff = Image.new("RGBA", img.size)
    box = [round(cx - 325 * unit), brim - round(4 * unit), round(cx + 325 * unit), cuff_end]
    ImageDraw.Draw(cuff).rounded_rectangle(box, round(30 * unit), fill=dim(YARN["."], 0.34))
    for r in range(rib_rows):
        for c in range(ribs):
            u = (c - (ribs - 1) / 2) / (ribs / 2)
            light = round((112 - 54 * abs(u) ** 2.2 - 2.5 * r) / 3) * 3
            cuff.alpha_composite(stitch(round(rib) - S, round(rh), YARN["."], light), (round(cx - 325 * unit + c * rib) + S, round(brim + r * rh)))
    shape = Image.new("L", img.size, 0)
    ImageDraw.Draw(shape).rounded_rectangle(box, round(30 * unit), fill=255)
    cuff.putalpha(ImageChops.multiply(cuff.getchannel("A"), shape))
    under = Image.new("RGBA", img.size)
    under.paste((3, 12, 20, 210), (0, -round(9 * unit)), cuff.getchannel("A"))
    under = under.filter(ImageFilter.GaussianBlur(7 * unit))
    under.putalpha(ImageChops.multiply(under.getchannel("A"), img.getchannel("A")))
    img.alpha_composite(under)
    img.alpha_composite(cuff)
    pompom(img, cx, round(160 * unit), round(78 * unit), YARN["r"])
    return img.resize((size // S, size // S), Image.LANCZOS)


def moonlit(img):
    """Light the hat from behind, like everything on the ridge: a gold rim and a darker front, with some print grain."""
    alpha = img.getchannel("A")
    scale = img.width / 845
    rgb = np.asarray(img.convert("RGB")).astype(float)
    rows = np.linspace(0, 1, img.height)[:, None, None]
    rgb *= 0.98 - 0.42 * np.clip((rows - 0.3) / 0.7, 0, 1)
    # Soft folds, and a side turned away from the moon.
    across = np.linspace(-1, 1, img.width)[None, :, None]
    rgb *= 1 + 0.10 * np.sin(across * 11 + np.sin(rows * 5) * 0.9) + 0.13 * across

    def edge(blur, power):
        soft = np.asarray(alpha.filter(ImageFilter.GaussianBlur(blur * scale))).astype(float) / 255
        return np.clip((1 - soft) * 2, 0, 1)[..., None] ** power
    fade = np.clip(1.25 - rows * 0.95, 0.2, 1)
    knit = np.clip((rows - 0.24) / 0.04, 0.12, 1)  # the pom-pom's loose ends would glow as spikes
    rgb += np.array([255, 158, 40]) * edge(15, 1.6) * 0.8 * fade + np.array([255, 206, 110]) * edge(3.5, 1.6) * 0.95 * fade * knit
    grain = np.random.default_rng(4).normal(0, 1, rgb.shape[:2])
    grain = Image.fromarray(np.clip(128 + 40 * grain, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8))
    rgb *= 1 + 0.17 * (np.asarray(grain).astype(float)[..., None] - 128) / 40
    out = Image.fromarray(np.clip(rgb, 0, 255).astype("uint8")).convert("RGBA")
    out.putalpha(alpha)
    return out


def golden(img):
    """Turn the scene's orange light into gold. The blues stay."""
    px = np.asarray(img.convert("RGB")).astype(float) / 255
    high, low = px.max(-1), px.min(-1)
    span = np.maximum(high - low, 1e-6)
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    hue = np.where(high == r, ((g - b) / span) % 6, 9.0) * 60
    warm = np.clip((62 - np.abs(hue - 18)) / 22, 0, 1) * np.clip(span / 0.10, 0, 1)
    target = np.clip(39 + (hue - 18) * 0.35, 33, 48) / 60
    turned = np.stack([high, low + span * target, low], -1)
    turned = np.clip(turned * (1 + 0.04 * warm[..., None]), 0, 1)
    out = px * (1 - warm[..., None]) + turned * warm[..., None]
    return Image.fromarray((out * 255).round().astype("uint8")).convert("RGBA")


def glow(img, points, color, width):
    """A strand of yarn that gives off light."""
    layer = Image.new("RGBA", (img.width * S, img.height * S))
    draw = ImageDraw.Draw(layer)
    draw.line([(x * S, y * S) for x, y in points], fill=color + (255,), width=round(width * S), joint="curve")
    layer = layer.resize(img.size, Image.LANCZOS)
    halo = layer.filter(ImageFilter.GaussianBlur(7))
    for _ in range(2):
        img.alpha_composite(halo)
    img.alpha_composite(layer)


# Where each layer of the banner begins, traced along its skyline. Each one is filled down to the bottom.
SKYLINES = {
    "range": """0 655 584 519 721 445 850 381 995 302 1100 270 1142 288 1164 310 1174 309 1201 295 1224 314 1248 320
        1268 307 1285 295 1294 294 1307 284 1329 296 1346 310 1364 318 1384 321 1404 336 1424 345 1437 344
        1450 337 1464 349 1483 356 1502 366 1514 364 1530 351 1545 343 1558 331 1580 328 1594 316 1610 305
        1631 299 1653 294 1665 292 1687 277 1708 284 1732 287 1748 295 1760 296 1776 288 1795 280 1875 207
        1944 220""",
    "foothills": """0 661 48 648 81 656 138 636 234 685 362 656 401 641 472 680 619 634 681 646 762 611 824 586
        867 587 916 609 980 595 1040 606 1111 601 1174 616 1308 575 1432 607 1510 588 1664 560 1790 510
        1880 466 1944 453""",
    "summit": """505 809 563 791 614 770 674 756 712 742 737 714 755 699 779 691 812 689 851 664 892 654 918 651
        946 654 986 640 1009 644 1040 653 1064 653 1091 663 1140 700 1600 700 1651 684 1694 683 1739 677
        1772 678 1810 673 1831 675 1879 697 1944 711""",
}


def cut(img, layer):
    """Keep only what lies below a layer's skyline."""
    numbers = [int(n) for n in SKYLINES[layer].split()]
    points = [(x * S, y * S) for x, y in zip(numbers[::2], numbers[1::2])]
    shape = Image.new("L", (img.width * S, img.height * S), 0)
    ImageDraw.Draw(shape).polygon([*points, (img.width * S, img.height * S), (points[0][0], img.height * S)], fill=255)
    out = img.copy()
    out.putalpha(shape.resize(img.size, Image.LANCZOS))
    return out


def banner():
    """The scene in layers, back to front. The page moves them at different speeds as it scrolls."""
    summit = golden(Image.open(OUT / "summit.webp"))
    ridges = golden(Image.open(OUT / "ridges.webp").resize(summit.size, Image.LANCZOS))
    return {"sky": ridges, "range": cut(ridges, "range"), "foothills": cut(ridges, "foothills"),
            "summit": scene(cut(summit, "summit"))}


def scene(img):
    """Put the hat and its yarn on the rock."""
    cx, width = 1371, 668
    beanie = moonlit(hat(width))
    left, top = cx - beanie.width // 2, 746 - round(752 / 650 * width)
    shadow = Image.new("RGBA", img.size)
    ImageDraw.Draw(shadow).ellipse([cx - 372, 700, cx + 372, 772], fill=(2, 9, 16, 235))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(11)))
    # The loose end of the yarn runs down the rock and off across the hills.
    strand = []
    for i in range(400):
        t = i / 399
        x = 1086 - 1100 * t
        strand.append((x, 722 + 30 * math.sin(t * 9.5) * (1 - t * 0.55) - 74 * t + 12 * math.sin(t * 23) * t * (1 - t)))
    glow(img, strand, GOLD, 3.4)
    img.alpha_composite(beanie, (left, top))
    return img


def title(img, font):
    layer = Image.new("RGBA", (img.width * S, img.height * S))
    draw = ImageDraw.Draw(layer)
    face = ImageFont.truetype(font, 172 * S)
    axes = face.get_variation_axes()
    face.set_variation_by_axes([32 if b"ptical" in a["name"] else 800 for a in axes])
    for text, y, color in (("Beanie\u2019s", 128, IVORY), ("Skills", 292, GOLD)):
        x = 74 * S
        for letter, following in zip(text, text[1:] + " "):
            draw.text((x, y * S), letter, font=face, fill=color + (255,))
            x += face.getlength(letter + following) - face.getlength(following) - 4 * S
    img.alpha_composite(layer.resize(img.size, Image.LANCZOS))


def main():
    if len(sys.argv) > 2:
        raise SystemExit(__doc__)
    SITE.mkdir(parents=True, exist_ok=True)
    for name, layer in banner().items():
        layer = layer.convert("RGB") if name == "sky" else layer
        layer.save(SITE / f"{name}.webp", quality=84, method=6)
    header = Image.open(OUT / "beanies-skills.webp").convert("RGB")
    header.resize((1200, 500), Image.LANCZOS).save(SITE / "card.jpg", quality=88)  # for links shared elsewhere
    if len(sys.argv) == 1:
        return
    img = scene(golden(Image.open(OUT / "summit.webp")))
    square = img.crop((1371 - 404, 0, 1371 + 404, 808)).convert("RGB")
    square.resize((512, 512), Image.LANCZOS).save(OUT / "beanies-skills-avatar.png", optimize=True)
    title(img, sys.argv[1])
    img.convert("RGB").save(OUT / "beanies-skills.webp", quality=88, method=6)


if __name__ == "__main__":
    main()

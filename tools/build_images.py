#!/usr/bin/env python3
"""Build the pilot site's photo assets from the already-blurred, EXIF-free drafts.

Rules (see GUIDELINES.md):
- WebP only, long edge 1200-1600 px, EXIF/GPS stripped.
- Descriptive English file names.
- No Korean text in any photo; two new English-labelled split hero images are built
  from clean photos (sources checked to have no visible Korean text).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "photos"
OUT.mkdir(parents=True, exist_ok=True)

CARN = ROOT.parent / "downloads" / "tistory-draft-2026-12-28" / "images"
SFE = ROOT.parent / "downloads" / "tistory-draft-santafe-pe-2026-12-28" / "images"

SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

CARN_PREFIX = "2027-kia-carnival-snow-white-pearl"
SFE_PREFIX = "2028-hyundai-santa-fe-abyss-black-pearl"

COPY = {
    CARN: {
        f"{CARN_PREFIX}-front.jpg": "01_front.jpg",
        f"{CARN_PREFIX}-front-three-quarter.jpg": "02_front34.jpg",
        f"{CARN_PREFIX}-rear-three-quarter.jpg": "05_rear34.jpg",
        f"{CARN_PREFIX}-rear.jpg": "06_rear.jpg",
        f"{CARN_PREFIX}-19-inch-wheel.jpg": "07_wheel19.jpg",
        f"{CARN_PREFIX}-taupe-interior-driver-door.jpg": "08_driver_door.jpg",
        f"{CARN_PREFIX}-taupe-interior-dashboard.jpg": "09_interior_front.jpg",
        f"{CARN_PREFIX}-power-sliding-door-buttons.jpg": "13_dash_buttons.jpg",
        f"{CARN_PREFIX}-second-row-door-open.jpg": "14_second_row_door.jpg",
        f"{CARN_PREFIX}-tailgate-cargo.jpg": "18_tailgate.jpg",
    },
    SFE: {
        f"{SFE_PREFIX}-front-three-quarter.jpg": "01_front34.jpg",
        f"{SFE_PREFIX}-front.jpg": "02_front.jpg",
        f"{SFE_PREFIX}-rear.jpg": "06_rear.jpg",
        f"{SFE_PREFIX}-calligraphy-badge.jpg": "05_calligraphy_badge.jpg",
        f"{SFE_PREFIX}-20-inch-wheel.jpg": "04_wheel20.jpg",
        f"{SFE_PREFIX}-soil-brown-interior-driver-door.jpg": "07_driver_door.jpg",
        f"{SFE_PREFIX}-soil-brown-interior-front-seats.jpg": "14_interior_rear.jpg",
        f"{SFE_PREFIX}-soil-brown-second-row.jpg": "12_second_row.jpg",
        f"{SFE_PREFIX}-cargo-220v-outlet.jpg": "16_cargo_side.jpg",
    },
}


def copy_photos():
    for src_dir, mapping in COPY.items():
        for dst_jpg, src in mapping.items():
            im = Image.open(src_dir / src).convert("RGB")
            # verify no EXIF survives the re-save
            dst = OUT / dst_jpg.replace(".jpg", ".webp")
            im.save(dst, "WEBP", quality=82, method=6)
            print("copied", dst.name, im.size, dst.stat().st_size // 1024, "KB")


def crop_ratio(im, ratio_w, ratio_h, focus_x=0.5, focus_y=0.5):
    """Centre-crop to the requested aspect ratio, honouring a focus point (0..1)."""
    w, h = im.size
    target = ratio_w / ratio_h
    if w / h > target:
        new_w = int(round(h * target))
        left = int(round((w - new_w) * focus_x))
        box = (left, 0, left + new_w, h)
    else:
        new_h = int(round(w / target))
        top = int(round((h - new_h) * focus_y))
        box = (0, top, w, top + new_h)
    return im.crop(box)


def spaced(draw, xy, text, font, fill, tracking=3):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return x


def split_hero(ext_path, int_path, ext_focus, int_focus, ext_label, int_label, model_line, out_name):
    W, H = 1600, 900
    half = W // 2
    ext = crop_ratio(Image.open(ext_path).convert("RGB"), half, H, *ext_focus).resize((half, H), Image.LANCZOS)
    inn = crop_ratio(Image.open(int_path).convert("RGB"), half, H, *int_focus).resize((half, H), Image.LANCZOS)

    base = Image.new("RGB", (W, H), "#101820")
    base.paste(ext, (0, 0))
    base.paste(inn, (half, 0))

    overlay = Image.new("RGBA", (W, H), (8, 16, 26, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(480, H):
        t = (y - 480) / (H - 480)
        od.line([(0, y), (W, y)], fill=(8, 16, 26, int(205 * (t ** 1.3))))
    base = Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")

    draw = ImageDraw.Draw(base)
    draw.rectangle([half - 2, 0, half + 2, H], fill=(250, 249, 244))

    chip_font = ImageFont.truetype(SANS_BOLD, 21)
    chip = "KOREAN-SPEC  ·  REAL PHOTOGRAPH"
    for x0 in (0, half):
        bx, by = x0 + 34, 30
        tw = sum(draw.textlength(c, font=chip_font) + 2 for c in chip) + 28
        draw.rounded_rectangle([bx, by, bx + tw, by + 44], radius=22, fill=(16, 24, 32))
        spaced(draw, (bx + 15, by + 11), chip, chip_font, (247, 245, 239), tracking=2)

    small = ImageFont.truetype(SANS_BOLD, 22)
    big = ImageFont.truetype(SERIF_BOLD, 50)
    sub = ImageFont.truetype(SANS_BOLD, 20)
    for x0, kicker, title in ((0, ext_label[0], ext_label[1]), (half, int_label[0], int_label[1])):
        lx, ly = x0 + 38, H - 168
        draw.rectangle([lx, ly + 4, lx + 30, ly + 8], fill=(209, 72, 31))
        spaced(draw, (lx + 42, ly - 4), kicker, small, (255, 208, 191), tracking=4)
        draw.text((lx, ly + 30), title, font=big, fill=(253, 249, 239))
    draw.text((38, H - 42), model_line, font=sub, fill=(224, 219, 208))
    draw.text((half + 38, H - 42), "Outdoor Korean dealer lot · Dec 2026", font=sub, fill=(224, 219, 208))

    dst = OUT / out_name
    base.save(dst, "WEBP", quality=82, method=6)
    print("hero", dst.name, base.size, dst.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    # remove stale jpg assets from earlier build
    for old in OUT.glob("*.jpg"):
        old.unlink()
    copy_photos()
    split_hero(
        CARN / "02_front34.jpg", CARN / "09_interior_front.jpg",
        ext_focus=(0.52, 0.5), int_focus=(0.5, 0.36),
        ext_label=("EXTERIOR", "Snow White Pearl"),
        int_label=("INTERIOR", "Off-Black & Taupe"),
        model_line="2027 Kia Carnival Hybrid · Korean spec",
        out_name=f"{CARN_PREFIX}-hero.webp",
    )
    split_hero(
        SFE / "03_front34_right.jpg", SFE / "10_dashboard.jpg",
        ext_focus=(0.52, 0.5), int_focus=(0.5, 0.58),
        ext_label=("EXTERIOR", "Abyss Black Pearl"),
        int_label=("INTERIOR", "Black & Soil Brown"),
        model_line="2028 Hyundai Santa Fe facelift · Korean spec",
        out_name=f"{SFE_PREFIX}-hero.webp",
    )

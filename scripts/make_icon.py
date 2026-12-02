#!/usr/bin/env python3
"""Generate the SolHelper app icon (adaptive foreground/background + legacy mipmaps + 512px)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
OUT = Path(__file__).resolve().parents[1] / "android" / "icon"
S = 1024
GREEN_TOP, GREEN_BOT = (22, 140, 80), (6, 60, 48)

def background():
    im = Image.new("RGB", (S, S)); px = im.load()
    for y in range(S):
        t = y / (S - 1)
        c = tuple(int(GREEN_TOP[i] * (1 - t) + GREEN_BOT[i] * t) for i in range(3))
        for x in range(S): px[x, y] = c
    return im

def spade(d, cx, cy, r, fill):
    d.ellipse([cx - 1.7 * r, cy - 0.7 * r, cx + 0.05 * r, cy + 1.0 * r], fill=fill)
    d.ellipse([cx - 0.05 * r, cy - 0.7 * r, cx + 1.7 * r, cy + 1.0 * r], fill=fill)
    d.polygon([(cx, cy - 2.2 * r), (cx - 1.62 * r, cy + 0.1 * r), (cx - 0.9 * r, cy + 0.5 * r),
               (cx + 0.9 * r, cy + 0.5 * r), (cx + 1.62 * r, cy + 0.1 * r)], fill=fill)
    d.polygon([(cx, cy + 0.6 * r), (cx - 0.55 * r, cy + 2.0 * r), (cx + 0.55 * r, cy + 2.0 * r)], fill=fill)

def sparkle(d, cx, cy, r, fill):
    d.polygon([(cx, cy - r), (cx + r * .28, cy - r * .28), (cx + r, cy), (cx + r * .28, cy + r * .28),
               (cx, cy + r), (cx - r * .28, cy + r * .28), (cx - r, cy), (cx - r * .28, cy - r * .28)], fill=fill)

def foreground():
    """Transparent layer; artwork kept inside the 66% safe zone of the adaptive icon."""
    fg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    card = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    w, h = 400, 560; x0, y0 = (S - w) // 2, (S - h) // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 46, fill=(252, 252, 248, 255), outline=(190, 225, 232, 255), width=8)
    spade(d, S // 2, S // 2 - 10, 62, (28, 28, 32, 255))
    spade(d, x0 + 62, y0 + 92, 17, (28, 28, 32, 255))
    card = card.rotate(-6, resample=Image.BICUBIC, center=(S // 2, S // 2))
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 110), mask=card.split()[3]); shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    fg.alpha_composite(shadow, (8, 18)); fg.alpha_composite(card)
    d2 = ImageDraw.Draw(fg)
    sparkle(d2, 672, 336, 92, (255, 205, 64, 255)); sparkle(d2, 760, 462, 38, (255, 235, 150, 255))
    return fg

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    bg, fg = background(), foreground()
    bg.save(OUT / "ic_launcher_background.png"); fg.save(OUT / "ic_launcher_foreground.png")
    full = bg.convert("RGBA"); full.alpha_composite(fg)
    mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], 230, fill=255)
    legacy = Image.new("RGBA", (S, S), (0, 0, 0, 0)); legacy.paste(full, mask=mask)
    legacy.resize((512, 512), Image.LANCZOS).save(OUT / "play_store_512.png")
    for name, px in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
        d = OUT / f"mipmap-{name}"; d.mkdir(exist_ok=True)
        legacy.resize((px, px), Image.LANCZOS).save(d / "ic_launcher.png")
        legacy.resize((px, px), Image.LANCZOS).save(d / "ic_launcher_round.png")
    preview = Image.new("RGBA", (1100, 560), (240, 240, 240, 255))
    preview.alpha_composite(legacy.resize((512, 512), Image.LANCZOS), (24, 24))
    c = Image.new("RGBA", (S, S), (0, 0, 0, 0)); c.paste(full, mask=Image.new("L", (S, S), 0))
    circ = Image.new("L", (S, S), 0); ImageDraw.Draw(circ).ellipse([0, 0, S - 1, S - 1], fill=255)
    cc = Image.new("RGBA", (S, S), (0, 0, 0, 0)); cc.paste(full, mask=circ)
    preview.alpha_composite(cc.resize((512, 512), Image.LANCZOS), (570, 24))
    preview.save(OUT / "preview.png")

if __name__ == "__main__":
    main()

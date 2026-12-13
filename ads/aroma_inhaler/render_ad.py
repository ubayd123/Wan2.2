"""Render a ~17s vertical (1080x1920) launch ad for the herbal aroma inhaler.

Works on CPU with only Pillow + ffmpeg. If Wan2.2 clips exist in ./wan_clips
(see generate_wan_clips.sh), they replace the still-image backgrounds of the
matching scenes automatically.

    python ads/aroma_inhaler/render_ad.py            # -> ads/aroma_inhaler/out/ad.mp4
"""
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = lambda n: os.path.join(HERE, "assets", n)
CLIPS = os.path.join(HERE, "wan_clips")
OUT = os.path.join(HERE, "out")

# ---- editable copy -------------------------------------------------------
BRAND = os.environ.get("AD_BRAND", "")          # e.g. AD_BRAND="Breeze" to show a name
W, H, FPS = 1080, 1920, 30
XF = 0.4                                         # crossfade seconds

GREEN = (31, 74, 60)
MINT = (120, 214, 196)
OFF = (246, 245, 241)
INK = (40, 44, 46)

FD = "/usr/share/fonts/opentype/inter/"
def font(w, s):
    return ImageFont.truetype(FD + {"b": "Inter-Bold.otf", "sb": "Inter-SemiBold.otf",
                                    "r": "Inter-Regular.otf", "l": "Inter-Light.otf"}[w], s)

ease = lambda x: 1 - (1 - max(0, min(1, x))) ** 3
clamp = lambda x: max(0.0, min(1.0, x))


def text(img, xy, s, f, fill, t=1.0, rise=40, anchor="ma"):
    """Draw text that fades/slides up as t goes 0->1."""
    if t <= 0:
        return
    k = ease(t)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((xy[0], xy[1] + (1 - k) * rise), s, font=f,
                               fill=fill + (int(255 * k),), anchor=anchor)
    img.alpha_composite(layer)


def cover(im, w, h, zoom=1.0, cx=0.5, cy=0.5):
    s = max(w / im.width, h / im.height) * zoom
    r = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    x = int((r.width - w) * cx); y = int((r.height - h) * cy)
    return r.crop((x, y, x + w, y + h))


def load_clip(name):
    """Decode a Wan2.2 clip to a list of RGBA frames (or None)."""
    p = os.path.join(CLIPS, name)
    if not os.path.exists(p):
        return None
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf",
                          f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                         capture_output=True, check=True).stdout
    n = W * H * 4
    print(f"using Wan clip {name}")
    return [Image.frombytes("RGBA", (W, H), raw[i:i + n]) for i in range(0, len(raw), n)]


def clip_frame(frames, lt, src_fps=24):
    return frames[min(len(frames) - 1, int(lt * src_fps))].copy()


# ---- assets ---------------------------------------------------------------
hero = Image.open(A("hero_peppermint.png")).convert("RGBA")
cut = Image.open(A("cutaway.png")).convert("RGBA")
flav = [(Image.open(A(f"flavour_{k}.png")).convert("RGBA"), n, c) for k, n, c in [
    ("peppermint", "Peppermint", (46, 150, 140)),
    ("citrus_mint", "Citrus Mint", (226, 120, 40)),
    ("strawberry_mint", "Strawberry Mint", (214, 70, 70))]]

# soft smoke texture for the opener
_smoke = Image.effect_noise((W // 8, H // 4), 90).convert("L").resize((W, H * 2), Image.BICUBIC)
_smoke = _smoke.filter(ImageFilter.GaussianBlur(40))

clips = {k: load_clip(k + ".mp4") for k in ("s1_smoke", "s2_hero", "s6_end")}


# ---- scenes: each takes local time lt (s) and returns RGBA WxH -------------
def s1(lt):  # the habit
    if clips["s1_smoke"]:
        im = clip_frame(clips["s1_smoke"], lt)
        im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 110)))
    else:
        im = Image.new("RGBA", (W, H), (22, 24, 26, 255))
        y = int(H * 0.6 - lt * 140)
        sm = _smoke.crop((0, y, W, y + H)).point(lambda v: max(0, v - 110) * 1.4)
        im.paste((170, 175, 178, 255), (0, 0), sm)
    text(im, (W / 2, 720), "Reaching for a cigarette", font("sb", 64), (235, 235, 235), lt / 0.6)
    text(im, (W / 2, 805), "out of habit?", font("sb", 64), (235, 235, 235), (lt - 0.35) / 0.6)
    text(im, (W / 2, 1010), "Reach for something", font("l", 70), MINT, (lt - 1.6) / 0.6)
    text(im, (W / 2, 1100), "fresh instead.", font("b", 88), MINT, (lt - 1.9) / 0.6)
    return im


def s2(lt):  # hero
    if clips["s2_hero"]:
        im = clip_frame(clips["s2_hero"], lt)
    else:
        im = Image.new("RGBA", (W, H), (236, 237, 236, 255))
        z = 1.0 + 0.06 * lt / 3.4
        h2 = int(H * 0.78)
        im.paste(cover(hero, W, h2, zoom=z * 1.02, cx=0.5, cy=0.35), (0, H - h2))
        fade = Image.linear_gradient("L").resize((W, 220))
        im.paste((236, 237, 236, 255), (0, H - h2), fade.transpose(Image.FLIP_TOP_BOTTOM))
    text(im, (W / 2, 190), "Peppermint", font("b", 110), GREEN, lt / 0.6)
    text(im, (W / 2, 330), "Cool, crisp and refreshing.", font("r", 52), INK, (lt - 0.3) / 0.6)
    return im


def s3(lt):  # what's inside
    im = Image.new("RGBA", (W, H), OFF + (255,))
    text(im, (W / 2, 200), "What's inside?", font("b", 96), GREEN, lt / 0.6)
    z = 1.0 + 0.05 * lt / 3.4
    cw = int(1000 * z)
    c = cut.resize((cw, int(cut.height * cw / cut.width)), Image.LANCZOS)
    k = ease(lt / 0.8)
    card = Image.new("RGBA", (c.width + 40, c.height + 40), (255, 255, 255, 255))
    card.alpha_composite(c, (20, 20))
    im.alpha_composite(card, ((W - card.width) // 2, int(560 + (1 - k) * 80)))
    text(im, (W / 2, 1360), "Herbal granules infused with", font("sb", 54), INK, (lt - 0.9) / 0.6)
    text(im, (W / 2, 1435), "natural essential oils.", font("sb", 54), INK, (lt - 1.1) / 0.6)
    text(im, (W / 2, 1580), "No flame. No smoke.", font("b", 64), GREEN, (lt - 1.8) / 0.6)
    text(im, (W / 2, 1665), "Just a fresh breath.", font("l", 60), GREEN, (lt - 2.1) / 0.6)
    return im


def s4(lt):  # flavours
    im = Image.new("RGBA", (W, H), OFF + (255,))
    text(im, (W / 2, 220), "Three flavours.", font("b", 96), GREEN, lt / 0.6)
    text(im, (W / 2, 350), "One fresh habit.", font("l", 70), GREEN, (lt - 0.3) / 0.6)
    for i, (img, name, col) in enumerate(flav):
        k = ease((lt - 0.4 - i * 0.3) / 0.7)
        if k <= 0:
            continue
        size = 460
        tile = img.resize((size, int(img.height * size / img.width)), Image.LANCZOS)
        m = Image.new("L", tile.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, tile.width - 1, tile.height - 1), 36, fill=255)
        tile.putalpha(m)
        y = 540 + i * 440
        x = (80 if i % 2 == 0 else W - 80 - size) + int((1 - k) * (-500 if i % 2 == 0 else 500))
        im.alpha_composite(tile, (x, y))
        tx = x + size + 50 if i % 2 == 0 else x - 50
        text(im, (tx, y + 180), name, font("b", 54), col, k, rise=0,
             anchor="la" if i % 2 == 0 else "ra")
    return im


def s5(lt):  # proof points
    im = Image.new("RGBA", (W, H), GREEN + (255,))
    text(im, (W / 2, 470), "5×", font("b", 300), MINT, lt / 0.6)
    text(im, (W / 2, 820), "longer usage*", font("sb", 64), OFF, (lt - 0.25) / 0.6)
    text(im, (W / 2, 1010), "500%", font("b", 240), MINT, (lt - 0.6) / 0.6)
    text(im, (W / 2, 1290), "cooling intensity*", font("sb", 64), OFF, (lt - 0.85) / 0.6)
    text(im, (W / 2, 1680), "*Compared with standard cotton cores.", font("r", 36),
         (180, 200, 192), (lt - 1.0) / 0.6, rise=0)
    return im


def s6(lt):  # end card
    if clips["s6_end"]:
        im = clip_frame(clips["s6_end"], lt)
    else:
        im = Image.new("RGBA", (W, H), (236, 237, 236, 255))
        h2 = int(H * 0.62)
        im.paste(cover(hero, W, h2, zoom=1.0 + 0.04 * lt / 3, cy=0.3), (0, 0))
        fade = Image.linear_gradient("L").resize((W, 260))
        im.paste((236, 237, 236, 255), (0, h2 - 260), fade)
    y0 = 1230
    if BRAND:
        text(im, (W / 2, y0 - 120), BRAND, font("b", 96), GREEN, lt / 0.6)
    text(im, (W / 2, y0), "Swap the smoke break", font("sb", 66), INK, (lt - 0.1) / 0.6)
    text(im, (W / 2, y0 + 85), "for a fresh one.", font("sb", 66), INK, (lt - 0.3) / 0.6)
    k = ease((lt - 0.8) / 0.6)
    if k > 0:
        pill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(pill)
        d.rounded_rectangle((W / 2 - 290, y0 + 250, W / 2 + 290, y0 + 380), 65,
                            fill=GREEN + (int(255 * k),))
        d.text((W / 2, y0 + 315), "COMING SOON", font=font("b", 60),
               fill=OFF + (int(255 * k),), anchor="mm")
        im.alpha_composite(pill)
    text(im, (W / 2, y0 + 470), "Herbal aroma inhaler  ·  Peppermint  ·  Citrus Mint  ·  Strawberry Mint",
         font("r", 30), (110, 115, 115), (lt - 1.2) / 0.6, rise=0)
    return im


SCENES = [(s1, 3.4), (s2, 3.2), (s3, 3.6), (s4, 3.2), (s5, 2.8), (s6, 3.4)]


def frame(t):
    start, out = 0.0, None
    for i, (fn, d) in enumerate(SCENES):
        end = start + d
        if start - XF <= t < end or (i == len(SCENES) - 1 and t >= start):
            img = fn(t - start + (XF if i else 0)) if t >= start - XF else None
            a = clamp((t - (start - XF)) / XF) if i else 1.0
            out = img if out is None else Image.blend(out, img, a)
        start = end
    return out.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    total = sum(d for _, d in SCENES)
    dst = os.path.join(OUT, "ad.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                           "-preset", "medium", "-movflags", "+faststart", dst],
                          stdin=subprocess.PIPE)
    n = int(total * FPS)
    for i in range(n):
        ff.stdin.write(frame(i / FPS).tobytes())
        if i % FPS == 0:
            print(f"\r{i}/{n}", end="", file=sys.stderr)
    ff.stdin.close()
    ff.wait()
    print(f"\nwrote {dst} ({total:.1f}s)")


if __name__ == "__main__":
    main()

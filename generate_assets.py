"""
Portfolio asset generator - v2
All assets reshaped to match Logitech reference:
  near-black interior, rough outer concrete, dramatic right-side spotlight,
  hard vignette, cyan accent elements, annotation callout style.
Run: python generate_assets.py
"""

import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "static", "img")
os.makedirs(OUT, exist_ok=True)

ACCENT     = (0, 229, 255)
TEXT_WHITE = (255, 255, 255)
TEXT_GREY  = (160, 160, 160)
BG_CARD    = (26, 26, 26)


def save(img: Image.Image, name: str):
    path = os.path.join(OUT, name)
    img.save(path)
    print(f"  OK  {name}  ({img.size[0]}x{img.size[1]})")


# ── Shared helpers ──────────────────────────────────────────────────────────

def multi_scale_noise(W, H, seed=42, scales=None, weights=None):
    """Layered noise at multiple scales to simulate rough concrete/stone."""
    if scales is None:
        scales  = [20, 8, 3, 1]
        weights = [0.50, 0.28, 0.14, 0.08]
    rng = np.random.default_rng(seed)
    tex = np.zeros((H, W), dtype=np.float32)
    for scale, w in zip(scales, weights):
        ch, cw = max(2, H // scale), max(2, W // scale)
        layer = rng.uniform(0, 1, (ch, cw)).astype(np.float32)
        resized = np.array(
            Image.fromarray((layer * 255).astype(np.uint8), "L")
                 .resize((W, H), Image.BILINEAR),
            dtype=np.float32,
        ) / 255.0
        tex += resized * w
    mn, mx = tex.min(), tex.max()
    return (tex - mn) / (mx - mn)   # 0-1


def vignette(rgb: np.ndarray, strength: float = 0.95) -> np.ndarray:
    """Darken corners to near-black — hard like the Logitech reference."""
    H, W = rgb.shape[:2]
    cx, cy = W / 2.0, H / 2.0
    Y, X = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((X - cx) / cx) ** 2 + ((Y - cy) / cy) ** 2)
    mask = np.clip(1.0 - dist * strength, 0.0, 1.0)[:, :, np.newaxis]
    return np.clip(rgb * mask, 0, 255).astype(np.uint8)


def spotlight(rgb: np.ndarray,
              cx_frac=0.68, cy_frac=0.50,
              rx_frac=0.42, ry_frac=0.58,
              intensity=45, falloff=2.2) -> np.ndarray:
    """
    Soft elliptical spotlight — matches the product backlight in the Logitech ref.
    Right-of-centre by default so the left text zone stays dark.
    """
    H, W = rgb.shape[:2]
    cx = W * cx_frac
    cy = H * cy_frac
    rx = W * rx_frac
    ry = H * ry_frac
    Y, X = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)
    light = np.clip(1.0 - dist, 0.0, 1.0) ** falloff
    return np.clip(rgb.astype(np.float32) + light[:, :, np.newaxis] * intensity,
                   0, 255).astype(np.uint8)


def load_font(size, bold=False):
    names = (["arialbd.ttf", "Arial Bold.ttf"] if bold else
             ["arial.ttf", "Arial.ttf", "DejaVuSans.ttf"])
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except Exception:
            pass
    return ImageFont.load_default()


# ── 1. hero-bg.png ──────────────────────────────────────────────────────────
# Near-black interior with barely-visible texture + dominant right spotlight.
# Left zone is kept very dark so white text has contrast.
def hero_bg():
    W, H = 1920, 1080
    tex = multi_scale_noise(W, H, seed=42)

    # map texture to a very dark range (5-22) — mimics the Logitech interior
    dark = tex * 17 + 5
    rgb = np.stack([dark, dark, dark], axis=-1)

    # faint warm concrete tint (avoids pure digital-grey)
    rgb[:, :, 0] += tex * 5
    rgb[:, :, 1] += tex * 2

    rgb = np.clip(rgb, 0, 255).astype(np.uint8)

    # right-side dramatic spotlight (where the "product" / hero visual lives)
    rgb = spotlight(rgb, cx_frac=0.70, cy_frac=0.50, rx_frac=0.42, ry_frac=0.62, intensity=48)

    # hard vignette — edges collapse to black, same as Logitech reference
    rgb = vignette(rgb, strength=0.97)

    # very subtle horizontal scan-line texture
    rgb[::4, :, :] = np.clip(rgb[::4, :, :].astype(int) - 3, 0, 255)

    save(Image.fromarray(rgb, "RGB"), "hero-bg.png")


# ── 2. outer-texture.png ────────────────────────────────────────────────────
# The rough concrete/stone seen OUTSIDE the browser frame in the Logitech ref.
# Used for alternate sections or full-bleed about/contact backgrounds.
def outer_texture():
    W, H = 1920, 1080
    tex = multi_scale_noise(W, H, seed=7,
                            scales=[12, 5, 2, 1],
                            weights=[0.45, 0.30, 0.16, 0.09])
    # lighter range (30-80) — visible rough grey, the outer-frame look
    dark = tex * 50 + 30
    rgb = np.stack([dark, dark, dark], axis=-1)
    # slight cool grey tint
    rgb[:, :, 2] += tex * 4
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)

    # centre vignette pulls it darker in the middle (so content pops on top)
    rgb = vignette(rgb, strength=0.55)

    # subtle fine grain on top
    rng = np.random.default_rng(7)
    noise = rng.integers(-8, 8, (H, W, 3), dtype=np.int16)
    rgb = np.clip(rgb.astype(np.int16) + noise, 0, 255).astype(np.uint8)

    save(Image.fromarray(rgb, "RGB"), "outer-texture.png")


# ── 3. product-spotlight.png ─────────────────────────────────────────────────
# Transparent RGBA overlay placed over the hero focal area.
# Simulates the soft backlight glow around the featured "product".
def product_spotlight():
    W, H = 1000, 800
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    cx, cy = W * 0.60, H * 0.50
    rx, ry = W * 0.50, H * 0.60
    Y, X = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)
    light = np.clip(1.0 - dist, 0.0, 1.0) ** 1.6

    # warm-white glow (not pure white — slightly warm like a real light)
    arr[:, :, 0] = np.clip(light * 255,   0, 255).astype(np.uint8)
    arr[:, :, 1] = np.clip(light * 240,   0, 255).astype(np.uint8)
    arr[:, :, 2] = np.clip(light * 215,   0, 255).astype(np.uint8)
    arr[:, :, 3] = np.clip(light * 55,    0, 255).astype(np.uint8)  # alpha — keep subtle

    img = Image.fromarray(arr, "RGBA").filter(ImageFilter.GaussianBlur(24))
    save(img, "product-spotlight.png")


# ── 4. project-card-bg.png ───────────────────────────────────────────────────
# Dark card with a subtle top-right rim light, like a product shot on dark table.
def project_card_bg():
    W, H = 600, 380
    tex = multi_scale_noise(W, H, seed=77)
    dark = tex * 14 + 14      # very dark
    rgb = np.stack([dark, dark, dark], axis=-1).astype(np.float32)

    # rim light from top-right corner
    Y, X = np.mgrid[0:H, 0:W]
    rim = np.exp(-((X - W * 1.0) ** 2 / (W * 0.45) ** 2 +
                   (Y - 0.0)     ** 2 / (H * 0.35) ** 2))
    rgb += rim[:, :, np.newaxis] * 22

    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    rgb = vignette(rgb, strength=0.65)

    img = Image.fromarray(rgb, "RGB")
    draw = ImageDraw.Draw(img)

    # 1-px cyan top edge — cards inherit the accent colour
    draw.line([(0, 0), (W, 0)], fill=ACCENT, width=1)
    # 1-px border overall
    draw.rectangle([0, 0, W - 1, H - 1], outline=(0, 229, 255), width=1)

    save(img, "project-card-bg.png")


# ── 5. circle-decoration.png ─────────────────────────────────────────────────
# Concentric rings like the Watchroom reference — placed behind hero focal point.
def circle_rings():
    SIZE = 700
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = SIZE // 2
    radii = [70, 140, 210, 290, 380]
    alphas = [110, 75, 50, 30, 14]
    for radius, alpha in zip(radii, alphas):
        box = [cx - radius, cy - radius, cx + radius, cy + radius]
        draw.ellipse(box, outline=(*ACCENT, alpha), width=1)
    # compass accent dots on outermost ring
    outer_r = radii[-1]
    for angle_deg in [0, 90, 180, 270]:
        angle = math.radians(angle_deg)
        dx = int(outer_r * math.cos(angle))
        dy = int(outer_r * math.sin(angle))
        dot_r = 5
        draw.ellipse([cx + dx - dot_r, cy + dy - dot_r,
                      cx + dx + dot_r, cy + dy + dot_r],
                     fill=(*ACCENT, 220))
    # crosshair
    arm = 14
    draw.line([(cx - arm, cy), (cx + arm, cy)], fill=(*ACCENT, 130), width=1)
    draw.line([(cx, cy - arm), (cx, cy + arm)], fill=(*ACCENT, 130), width=1)
    save(img, "circle-decoration.png")


# ── 6. hero-glow.png ─────────────────────────────────────────────────────────
# Focused cyan radial bloom — placed as accent behind hero heading or icon.
def hero_glow():
    SIZE = 800
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    cx = cy = SIZE // 2
    draw = ImageDraw.Draw(img)
    for r in range(SIZE // 2, 0, -2):
        frac = r / (SIZE // 2)
        alpha = int(50 * (1 - frac) ** 2.8)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*ACCENT, alpha))
    img = img.filter(ImageFilter.GaussianBlur(20))
    save(img, "hero-glow.png")


# ── 7. annotation-dot.png ────────────────────────────────────────────────────
# Small cyan callout dot — exactly like the Logitech feature annotations.
def annotation_dot():
    SIZE = 28
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = SIZE // 2
    # soft outer halo
    for r in range(12, 4, -1):
        alpha = int(60 * ((12 - r) / 8))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*ACCENT, alpha))
    # solid core
    r = 4
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*ACCENT, 255))
    save(img, "annotation-dot.png")


# ── 8. nav-dot-active.png ────────────────────────────────────────────────────
# Active side navigation dot — filled cyan centre + outer ring, Logitech style.
def nav_dot_active():
    SIZE = 24
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = SIZE // 2
    # outer ring
    r_outer = 10
    draw.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer],
                 outline=(*ACCENT, 200), width=1)
    # inner solid dot
    r_inner = 3
    draw.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner],
                 fill=(*ACCENT, 255))
    save(img, "nav-dot-active.png")


# ── 9. nav-dot.png ───────────────────────────────────────────────────────────
# Inactive side navigation dot — small grey filled circle.
def nav_dot_inactive():
    SIZE = 24
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = SIZE // 2
    r = 3
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 120, 120, 180))
    save(img, "nav-dot.png")


# ── 10. profile-placeholder.png ──────────────────────────────────────────────
def profile_placeholder():
    SIZE = 400
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = SIZE // 2
    # outer glow halo
    for r in range(SIZE // 2, SIZE // 2 - 12, -1):
        alpha = int(110 * ((SIZE // 2 - r) / 12 + 0.05))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                     outline=(*ACCENT, alpha), width=1)
    # dark fill
    r = SIZE // 2 - 12
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*BG_CARD, 255))
    # cyan ring border
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ACCENT, width=3)
    # initials
    font_big = load_font(110, bold=True)
    font_sub = load_font(24)
    text = "AH"
    bbox = draw.textbbox((0, 0), text, font=font_big)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((SIZE - tw) / 2, (SIZE - th) / 2 - 20), text,
              fill=TEXT_WHITE, font=font_big)
    sub = "ABASIEKEME HANSON"
    bbox2 = draw.textbbox((0, 0), sub, font=font_sub)
    sw = bbox2[2] - bbox2[0]
    draw.text(((SIZE - sw) / 2, SIZE // 2 + 70), sub,
              fill=(*ACCENT, 180), font=font_sub)
    save(img, "profile-placeholder.png")


# ── 11. og-preview.png ───────────────────────────────────────────────────────
def og_preview():
    W, H = 1200, 630
    tex = multi_scale_noise(W, H, seed=11)
    dark = tex * 18 + 5
    rgb = np.stack([dark, dark, dark], axis=-1)
    rgb[:, :, 0] += tex * 4
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    rgb = spotlight(rgb, cx_frac=0.78, cy_frac=0.50, rx_frac=0.38, ry_frac=0.58, intensity=40)
    rgb = vignette(rgb, strength=0.90)
    img = Image.fromarray(rgb, "RGB")
    draw = ImageDraw.Draw(img)
    # left cyan accent bar
    draw.rectangle([58, 58, 64, H - 58], fill=ACCENT)
    # rings top-right
    for r, a in zip([170, 120, 75, 38], [16, 26, 40, 60]):
        draw.ellipse([W - 90 - r, 60 - r, W - 90 + r, 60 + r],
                     outline=(*ACCENT, a), width=1)
    fn  = load_font(68, bold=True)
    ft  = load_font(32)
    fsb = load_font(21)
    draw.text((100, 195), "Abasiekeme Hanson", fill=TEXT_WHITE, font=fn)
    draw.text((101, 287), "AI Engineer  &  Automation Developer", fill=ACCENT, font=ft)
    draw.text((101, 340), "Lagos, Nigeria", fill=TEXT_GREY, font=fsb)
    draw.text((100, H - 85),
              "Python  ·  ML  ·  Data Engineering  ·  Bots  ·  Crypto",
              fill=(140, 140, 140), font=fsb)
    save(img, "og-preview.png")


# ── 12. project-placeholder.png ──────────────────────────────────────────────
def project_placeholder():
    W, H = 600, 340
    tex = multi_scale_noise(W, H, seed=55)
    dark = tex * 12 + 8
    rgb = np.stack([dark, dark, dark], axis=-1).astype(np.float32)
    # centre-top soft spotlight (like a product on a dark table)
    Y, X = np.mgrid[0:H, 0:W]
    spot = np.exp(-((X - W * 0.50) ** 2 / (W * 0.28) ** 2 +
                    (Y - H * 0.45) ** 2 / (H * 0.35) ** 2))
    rgb += spot[:, :, np.newaxis] * 20
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    rgb = vignette(rgb, strength=0.75)
    img = Image.fromarray(rgb, "RGB")
    draw = ImageDraw.Draw(img)
    font = load_font(52)
    sym = "{ }"
    bbox = draw.textbbox((0, 0), sym, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((W - tw) / 2, (H - th) / 2), sym, fill=(*ACCENT, 50), font=font)
    draw.rectangle([0, 0, W - 1, H - 1], outline=(*ACCENT, 45), width=1)
    save(img, "project-placeholder.png")


# ── 13. dot-grid.png ─────────────────────────────────────────────────────────
def dot_grid():
    SIZE = 60
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = SIZE // 2
    draw.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=(*ACCENT, 28))
    save(img, "dot-grid.png")


# ── 14. divider.png ──────────────────────────────────────────────────────────
def divider():
    W, H = 1920, 2
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for x in range(W):
        frac = abs(x / W - 0.5) * 2
        alpha = int(105 * (1 - frac ** 1.4))
        draw.point((x, 0), fill=(*ACCENT, alpha))
        draw.point((x, 1), fill=(*ACCENT, alpha // 4))
    save(img, "divider.png")


# ── 15. favicon.png ──────────────────────────────────────────────────────────
def favicon():
    SIZE = 64
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([2, 2, SIZE - 2, SIZE - 2], fill=(*BG_CARD, 255))
    draw.ellipse([2, 2, SIZE - 2, SIZE - 2], outline=(*ACCENT, 210), width=2)
    font = load_font(26, bold=True)
    text = "AH"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((SIZE - tw) / 2, (SIZE - th) / 2 - 1), text, fill=ACCENT, font=font)
    save(img, "favicon.png")


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print(f"\nGenerating assets -> {OUT}\n")
    hero_bg()
    outer_texture()
    product_spotlight()
    project_card_bg()
    circle_rings()
    hero_glow()
    annotation_dot()
    nav_dot_active()
    nav_dot_inactive()
    profile_placeholder()
    og_preview()
    project_placeholder()
    dot_grid()
    divider()
    favicon()
    print("\nDone. 15 assets in static/img/\n")

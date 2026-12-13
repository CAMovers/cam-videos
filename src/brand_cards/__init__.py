"""Colorado Apartment Movers brand pieces for videos and cards (shared module).

Brand look from Musa's Dec 13, 2026 decision (claude/decision-musa-video-brand-colors-and-price-line-2026-12-13.md):
navy #002868, orange #F36C18, light #EEF2F8, white; Archivo (Black) for titles and big
numbers, Public Sans for body and lower thirds. No Montserrat in new work.

Every new render.py imports from here instead of copying colors, fonts or the logo bug.
Layout templates L1/L2/L3 (creative-plan §2) will be added here (target Dec 22).
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FONTS = os.path.join(ROOT, "brand", "fonts")
LOGO = os.path.join(ROOT, "src", "moving-costs", "logo.png")

NAVY = (0, 40, 104)
NAVY_DEEP = (0, 28, 74)
ORANGE = (243, 108, 24)
LIGHT = (238, 242, 248)
WHITE = (255, 255, 255)

SITE = "coloradoapartmentmovers.com"
PHONE = "(720) 253-6499"
NAME = "Colorado Apartment Movers"
END_LINES = ("Blankets, dollies and ratchet straps included",
             "Every charge in your estimate before you book")


def title_font(size):
    """Archivo Black: titles and big numbers."""
    return ImageFont.truetype(os.path.join(FONTS, "ArchivoBlack-Regular.ttf"), size)


def head_font(size, weight=800):
    """Archivo (variable): headings that need a weight other than Black."""
    f = ImageFont.truetype(os.path.join(FONTS, "Archivo[wdth,wght].ttf"), size)
    f.set_variation_by_axes([weight, 100])
    return f


def body_font(size, weight=500):
    """Public Sans (variable): body text and lower thirds."""
    f = ImageFont.truetype(os.path.join(FONTS, "PublicSans[wght].ttf"), size)
    f.set_variation_by_axes([weight])
    return f


def logo_disc(d, path=LOGO, ring=6):
    """Round logo with a white ring, as an RGBA image (d + 2*ring wide)."""
    im = Image.open(path).convert("RGBA").resize((d, d), Image.LANCZOS)
    mask = Image.new("L", (d, d), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, d - 1, d - 1), fill=255)
    out = Image.new("RGBA", (d + 2 * ring, d + 2 * ring), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, d + 2 * ring - 1, d + 2 * ring - 1), fill=WHITE + (255,))
    out.paste(im, (ring, ring), mask)
    return out


def logo_bug(canvas, W, top=40, right=50, d=104):
    """Logo bug + name pill, top right (every scene except the end card)."""
    dr = ImageDraw.Draw(canvas)
    lg = logo_disc(d)
    x = W - lg.width - right
    canvas.alpha_composite(lg, (x, top))
    f = body_font(30, 700)
    w = dr.textlength(NAME, font=f)
    cy = top + lg.height // 2
    dr.rounded_rectangle((x - w - 60, cy - 30, x - 10, cy + 30), 30, fill=NAVY_DEEP + (235,))
    dr.text((x - w - 38, cy - 19), NAME, font=f, fill=WHITE)


def centered(dr, W, y, text, font, fill):
    w = dr.textlength(text, font=font)
    dr.text(((W - w) / 2, y), text, font=font, fill=fill)
    return w


def end_card(W=1920, H=1080):
    """Brand end card: logo, name, the two standard lines, the website."""
    im = Image.new("RGBA", (W, H), NAVY + (255,))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, H - 14, W, H), fill=ORANGE)
    lg = logo_disc(300)
    im.alpha_composite(lg, ((W - lg.width) // 2, 130))
    centered(dr, W, 485, NAME, title_font(80), WHITE)
    centered(dr, W, 615, END_LINES[0], body_font(44, 500), WHITE)
    centered(dr, W, 675, END_LINES[1], body_font(44, 500), WHITE)
    centered(dr, W, 790, SITE, title_font(66), ORANGE)
    return im

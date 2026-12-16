"""Render 'Apartment Moving Checklist: 4 Weeks Out (Denver)' (Dec 2026, no prices).

Type-led video in the brand look (navy/orange, Archivo + Public Sans): a running
checklist per chapter with a 4-weeks-to-moving-day rail, timed to Arthur's one take
(narration/2026-12-13-apartment-moving-checklist/vo/full.mp3 + alignment.json).
Audio: src/common/cam_mix.py (-14 LUFS / -1 dBTP), voice + calm Pixabay bed + sting B.
Also writes captions (.srt), YouTube chapters (.txt) and the thumbnail (.jpg).

Usage: python render.py <out_dir> <sting.mp3> <musa_cutout.png> [bed.mp3]
(The sting, the bed and the cut-out are not in this public repo: Drive, CAM Marketing Photos.)
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from brand_cards import (NAVY, NAVY_DEEP, ORANGE, LIGHT, WHITE, SITE, PHONE, title_font,
                         head_font, body_font, logo_bug, logo_disc, centered, end_card)
from cam_mix import mix_video_audio

W, H, FPS = 1920, 1080, 30
NARR = os.path.join(HERE, "..", "..", "narration", "2026-12-13-apartment-moving-checklist")
VOICE_START = 0.5   # seconds of picture before Arthur starts
END_HOLD = 4.0      # end card after the last word (sting lands on it)
SLUG = "apartment-moving-checklist-denver"

STOPS = ["4 WEEKS", "3 WEEKS", "2 WEEKS", "1 WEEK", "MOVING DAY"]
CHAPTERS = [  # (rail stop, heading, YouTube chapter label, first scene index)
    (0, "4 WEEKS OUT", "Apartment moving checklist: 4 weeks out", 1),
    (1, "3 WEEKS OUT", "3 weeks out: pack what you won't use", 5),
    (2, "2 WEEKS OUT", "2 weeks out: kitchen and paperwork", 8),
    (3, "1 WEEK OUT", "1 week out: finish packing", 13),
    (4, "MOVING DAY", "Moving day checklist", 17),
]
# One short on-screen item per narration scene (scene 0 = title, 22-23 = close).
ITEMS = [None,
         "Book your movers",
         "Building rules: elevator, dock, parking",
         "Downsize before you pack",
         "Measure big pieces vs. doorways",
         "Pack what you won't miss",
         "Label every box on two sides",
         "Keep a first-night box open",
         "Kitchen: plates on edge, glasses nested",
         "Use up freezer and pantry food",
         "Change your address",
         "License, utilities and internet",
         "Written notice to your landlord",
         "Pack all but daily essentials",
         "Every box packed and taped",
         "Confirm elevator and parking",
         "Defrost the fridge the night before",
         "Walkthrough with your crew lead",
         "Keep valuables, documents, meds",
         "Tell the crew where boxes go",
         "Check every room, closet, cabinet",
         "Photos of the empty apartment",
         None, None]


def chapter_of(i):
    cur = None
    for c in CHAPTERS:
        if i >= c[3]:
            cur = c
    return cur


def base():
    im = Image.new("RGBA", (W, H), NAVY + (255,))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, 520, H), fill=NAVY_DEEP)
    dr.rectangle((0, H - 12, W, H), fill=ORANGE)
    return im, dr


def rail(dr, cur):
    """Left timeline: done stops get a check, the current one is orange."""
    x, y0, gap = 120, 230, 150
    dr.line((x, y0, x, y0 + gap * 4), fill=(255, 255, 255, 70), width=6)
    for k, s in enumerate(STOPS):
        y = y0 + gap * k
        if k < cur:
            dr.ellipse((x - 24, y - 24, x + 24, y + 24), fill=WHITE)
            dr.line((x - 11, y + 1, x - 3, y + 10, x + 13, y - 9), fill=NAVY, width=7, joint="curve")
            col = (255, 255, 255, 200)
        elif k == cur:
            dr.ellipse((x - 32, y - 32, x + 32, y + 32), fill=ORANGE)
            col = WHITE
        else:
            dr.ellipse((x - 20, y - 20, x + 20, y + 20), outline=(255, 255, 255, 110), width=5, fill=NAVY_DEEP)
            col = (255, 255, 255, 110)
        f = head_font(40 if k == cur else 34, 800 if k == cur else 600)
        dr.text((x + 62, y - 24), s, font=f, fill=col)


def checkbox(dr, x, y, s, done, active):
    if done:
        dr.rounded_rectangle((x, y, x + s, y + s), 10, fill=ORANGE)
        dr.line((x + s * .22, y + s * .52, x + s * .42, y + s * .72, x + s * .80, y + s * .28),
                fill=WHITE, width=8, joint="curve")
    else:
        dr.rounded_rectangle((x, y, x + s, y + s), 10, outline=ORANGE if active else (255, 255, 255, 120), width=6)


def checklist_frame(i):
    im, dr = base()
    ch = chapter_of(i)
    rail(dr, ch[0])
    logo_bug(im, W)
    dr.text((620, 150), ch[1], font=title_font(104), fill=ORANGE)
    y = 330
    for j in range(ch[3], i + 1):
        cur = j == i
        checkbox(dr, 620, y + 6, 58, done=not cur, active=cur)
        f = body_font(54, 700 if cur else 500)
        dr.text((710, y), ITEMS[j], font=f, fill=WHITE if cur else (255, 255, 255, 150))
        y += 116
    return im


def title_frame():
    im, dr = base()
    dr.rectangle((0, 0, W, H), fill=NAVY)
    dr.rectangle((0, H - 12, W, H), fill=ORANGE)
    lg = logo_disc(190)
    im.alpha_composite(lg, ((W - lg.width) // 2, 140))
    centered(dr, W, 400, "APARTMENT MOVING", title_font(124), WHITE)
    centered(dr, W, 545, "CHECKLIST", title_font(124), ORANGE)
    centered(dr, W, 730, "From 4 weeks out to moving day  ·  Denver", body_font(52, 600), LIGHT)
    return im


def close_frame(show_cta):
    im, dr = base()
    dr.rectangle((0, 0, W, H), fill=NAVY)
    dr.rectangle((0, H - 12, W, H), fill=ORANGE)
    logo_bug(im, W)
    centered(dr, W, 290, "Billed only for the hours", title_font(92), WHITE)
    centered(dr, W, 405, "our crew actually works", title_font(92), ORANGE)
    if show_cta:
        f = body_font(54, 700)
        label = "Get your free online estimate"
        centered(dr, W, 600, label, f, WHITE)
        centered(dr, W, 690, "Link in the description  ·  " + PHONE, body_font(50, 500), LIGHT)
    return im


def scene_times(al):
    """Start time (s, voice clock) of each scene's first spoken character."""
    a = al["alignment"]
    chars, starts = a["characters"], a["character_start_times_seconds"]
    out = []
    for s in al["scene_char_starts"]:
        k = s
        if chars[k] == "[":  # skip a [tag]
            while chars[k] != "]":
                k += 1
            k += 1
        while chars[k].isspace():
            k += 1
        out.append(starts[k])
    end = a["character_end_times_seconds"][-1]
    return out, end


def words(al):
    """(word, start, end) on the voice clock, [tags] dropped."""
    a = al["alignment"]
    c, s, e = a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]
    out, cur, t0, intag = [], "", None, False
    for ch, a0, a1 in zip(c, s, e):
        if ch == "[":
            intag = True
            continue
        if intag:
            intag = ch != "]"
            continue
        if ch.isspace():
            if cur:
                out.append((cur, t0, last))
            cur, t0 = "", None
            continue
        if not cur:
            t0 = a0
        cur += ch
        last = a1
    if cur:
        out.append((cur, t0, last))
    return out


def ts(t, sep=","):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", sep)


def write_srt(al, path):
    cues, cur = [], []
    for w in words(al):
        cur.append(w)
        text = " ".join(x[0] for x in cur)
        if len(text) >= 36 or w[0][-1] in ".?!" or (w[0][-1] in ",:" and len(text) > 22):
            cues.append(cur)
            cur = []
    if cur:
        cues.append(cur)
    with open(path, "w") as f:
        for n, c in enumerate(cues, 1):
            a, b = c[0][1] + VOICE_START, c[-1][2] + VOICE_START + 0.15
            if n < len(cues):
                b = min(b, cues[n][0][1] + VOICE_START - 0.02)
            f.write(f"{n}\n{ts(a)} --> {ts(b)}\n{' '.join(x[0] for x in c)}\n\n")
    return len(cues)


def thumbnail(cutout, path):
    T_W, T_H = 1280, 720
    im = Image.new("RGBA", (T_W, T_H), NAVY + (255,))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, T_H - 16, T_W, T_H), fill=ORANGE)
    # Round logo behind Musa (Brand Base §6 rule 7), Musa cropped at the hips.
    lg = logo_disc(430, ring=10)
    im.alpha_composite(lg, (T_W - lg.width - 40, 60))
    mu = Image.open(cutout).convert("RGBA")
    mu = mu.crop(mu.getchannel("A").getbbox())
    hip = int(mu.height * 0.80)          # stop above the knees, at the hips
    mu = mu.crop((0, 0, mu.width, hip))
    scale = (T_H - 20) / mu.height
    mu = mu.resize((int(mu.width * scale), int(mu.height * scale)), Image.LANCZOS)
    im.alpha_composite(mu, (T_W - mu.width - 10, T_H - 16 - mu.height + 16))
    # Max 5 words; every line fits left of Musa's hand (x < 700).
    lines = [("4-WEEK", WHITE, 150), ("MOVING PLAN", WHITE, 104), ("NOTHING", WHITE, 116), ("MISSED", ORANGE, 150)]
    y, max_w = 44, 640
    for text, col, size in lines:
        f = title_font(size)
        while dr.textlength(text, font=f) > max_w:
            size -= 2
            f = title_font(size)
        dr.text((50, y), text, font=f, fill=col, stroke_width=4, stroke_fill=NAVY_DEEP)
        y += int(size * 1.12)
    im.convert("RGB").save(path, quality=92)


def main(out_dir, sting, cutout, bed=None):
    os.makedirs(out_dir, exist_ok=True)
    work = os.path.join(out_dir, "work")
    os.makedirs(work, exist_ok=True)
    al = json.load(open(os.path.join(NARR, "vo", "alignment.json")))
    voice = os.path.join(NARR, "vo", "full.mp3")
    starts, vend = scene_times(al)
    n = len(starts)
    assert n == len(ITEMS) == 23 + 1, n

    # Picture timeline: (start, frame image) on the video clock.
    cuts = [(0.0, title_frame())]
    for i in range(1, 22):
        cuts.append((VOICE_START + starts[i] - 0.12, checklist_frame(i)))
    cuts.append((VOICE_START + starts[22] - 0.12, close_frame(False)))
    cuts.append((VOICE_START + starts[23] - 0.12, close_frame(True)))
    end_start = round(VOICE_START + vend + 0.35, 2)
    cuts.append((end_start, end_card()))
    total = round(end_start + END_HOLD, 2)

    lst = os.path.join(work, "frames.txt")
    with open(lst, "w") as f:
        for k, (t, im) in enumerate(cuts):
            p = os.path.join(work, f"f{k:02d}.png")
            im.convert("RGB").save(p)
            nxt = cuts[k + 1][0] if k + 1 < len(cuts) else total
            f.write(f"file '{p}'\nduration {nxt - t:.3f}\n")
        f.write(f"file '{p}'\n")
    silent = os.path.join(work, "picture.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "18", "-t", str(total), silent], check=True)

    audio = os.path.join(work, "final_audio.wav")
    r = mix_video_audio(voice=voice, music=bed, sting=sting, out=audio, total=total,
                        end_card_start=end_start, voice_start=VOICE_START)
    assert r["pass"], r
    out = os.path.join(out_dir, f"{SLUG}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", audio, "-map", "0:v",
                    "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", out], check=True)

    srt_n = write_srt(al, os.path.join(out_dir, f"{SLUG}.srt"))
    with open(os.path.join(out_dir, f"{SLUG}-chapters.txt"), "w") as f:
        for k, c in enumerate(CHAPTERS):
            t = 0.0 if k == 0 else VOICE_START + starts[c[3]] - 0.12
            f.write(f"{int(t // 60)}:{int(t % 60):02d} {c[2]}\n")
        t = VOICE_START + starts[22] - 0.12
        f.write(f"{int(t // 60)}:{int(t % 60):02d} Get your free moving estimate\n")
    thumbnail(cutout, os.path.join(out_dir, f"{SLUG}-thumb.jpg"))
    print(json.dumps({"video": out, "seconds": total, "cuts": len(cuts), "srt_cues": srt_n, "mix": r}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])

#!/usr/bin/env python3
"""Draw the entry image: one day of world news as a single picture.

Renders "THE WORLD IN ONE DAY" for Saturday 5 December 2026 at
1024x1024 with Pillow. New design (lesson of the 12/03 edition, which
finished 15,126th of 17,057 with $0): a purely typographic newspaper
page loses to images with drawn scenes, source tags and maps. So this
edition leads with a drawn scene (the Kaniv dam on the Dnipro) and a
locator map of Ukraine, keeps the story count low (hero + 3 secondary
+ 2 briefs), puts a source tag on every story, and uses large type so
headlines stay legible at 300px.

v4 changes (after the v3 review: all three reviewers NO-GO, legibility
the common failure, BLACK SEA label touching the map frame): source
pills enlarged to 22px, briefs to 22px, ALSO TODAY to 20px with a
shorter line, the map's southern coastline raised so the BLACK SEA
label (16px) sits clear of the frame, and the wording fixes from the
review (crowd at the Zaporizhzhia Christmas tree, civilians, MI6
over + military with Russian in the deck).

v5 changes (after the v4 review: Gemini GO; ChatGPT and Duck.ai NO-GO
on legibility, Duck.ai also on the headline implication and the Fort
Hood deck): source pills to 26px, brief headlines to 25px and decks to
24px, map pin labels to 18px, BLACK SEA raised 2px, ALSO TODAY to 24px
with two items (Gaza dropped), Fort Hood deck "First U.S. firing squad
since 1945.", MI6 headline "MI6: 600,000+ MILITARY DEATHS" with deck
"Russian toll, MI6 estimate.". Masthead steps and hero line heights
tightened to fit the larger type; the page ends at y=1015.

v6 changes (after the v5 review: all three NO-GO): Fort Hood deck back
to "First military firing squad since 1945." — the word "military" is
the qualifier that separates it from state firing squads (Utah 2010,
South Carolina 2025); the headline supplies "U.S.", and the full
46-character phrase cannot fit two lines at 26px. Map pin labels to
22px with repositioned labels (KYIV right of pin, KANIV above pin,
ZAPORIZHZHIA up-left of its pin, pin moved to x=220 so the label stays
inside the outline), BLACK SEA to 20px, brief decks to 27px, ALSO
TODAY to 28px with Gaza replacing Nvidia (Nvidia's 10-Q notice was
filed 4 Dec and first reported 4 Dec, so it fails the strict date rule;
Gaza flooding is Xinhua 5 Dec). Masthead and hero line heights
tightened again; the page ends at y=1015.

v7 changes (after the v6 review: Gemini GO; ChatGPT NO-GO on map
labels, BLACK SEA and two headlines; Duck.ai NO-GO on legibility math
and unviewed craft): Pakistan headline "GUNMEN STORM PAKISTAN MINE"
to "MILITANTS ATTACK PAKISTAN MINE" (matches the SCMP headline
"militants seize hostages"). Gambia headline "GAMBIA VOTES WITH
MARBLES" kept — the marble-voting method is documented in the research
file (Al Jazeera 5 Dec election coverage) and will be cited in the
review brief. Map pin labels to 26px with a redesigned layout (KYIV
right of pin, KANIV below its pin, ZAPORIZHZHIA pin moved east to
(245, 140) with its label up-left at y 130..156 so the 192px-wide
label stays inside the outline). BLACK SEA to 24px. No vertical
changes; the page still ends at y=1015.

v8 changes (after the v7 review: all three NO-GO, the only remaining
blocker the ZAPORIZHZHIA map label): the map is redrawn so all three
pins sit on the Dnipro (Kyiv north, Kaniv middle, Zaporizhzhia south
at (168, 168)) — the v7 eastern pin was a geographic error. KYIV label
right of its pin (unchanged). KANIV and ZAPORIZHZHIA labels above
their pins with a fill-coloured halo behind the text, so the river
line passes behind the labels instead of crossing the letters (a
192px-wide label cannot fit beside an on-river southern pin inside
the outline without crossing the river; the halo is the standard
cartographic fix). Leader line removed. BLACK SEA 24px unchanged.
Everything else unchanged; the page still ends at y=1015.

Every fact comes from news-research-1205.md (primary sources only);
claims that are unverified are labelled as claims, and no date is shown
for an event that did not happen or was not first reported on 5 December.

Run locally with:  python3 design/build_image.py
This script is a build tool only; the submitted program (main.py) ships
the rendered PNG as an asset and copies it, because the grading sandbox
has no Pillow.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)      # off-white newsprint
INK = (20, 16, 12)           # near-black ink
INK_SOFT = (43, 37, 30)      # body text
RED = (164, 18, 24)          # deep red accent
NAVY = (31, 58, 95)          # muted navy secondary
RULE_SOFT = (120, 110, 96)   # hairline grey-brown
SKY_TOP = (198, 208, 222)
SKY_BOT = (238, 230, 214)
RIVER = (95, 135, 170)
RIVER_LT = (150, 185, 210)
CONCRETE = (175, 175, 168)
CONCRETE_DK = (120, 120, 112)
CITY = (70, 80, 95)
SMOKE = (185, 185, 178)

W = H = 1024
MARGIN = 26
CW = W - 2 * MARGIN          # content width: 972

FONT_DIR = Path("/usr/share/fonts/truetype")
SERIF_BOLD = FONT_DIR / "liberation/LiberationSerif-Bold.ttf"
SANS_BOLD = FONT_DIR / "liberation/LiberationSans-Bold.ttf"
SANS = FONT_DIR / "liberation/LiberationSans-Regular.ttf"


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def text_w(draw, s, f) -> float:
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns lines that fit max_w."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, y, s, f, fill):
    draw.text(((W - text_w(draw, s, f)) / 2, y), s, font=f, fill=fill)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def globe(draw, cx, cy, r):
    """Small line globe: circle, equator, meridians, in navy."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=2)
    draw.ellipse([cx - r, cy - r // 3, cx + r, cy + r // 3],
                 outline=NAVY, width=1)
    draw.ellipse([cx - r // 3, cy - r, cx + r // 3, cy + r],
                 outline=NAVY, width=1)
    draw.line([cx - r, cy, cx + r, cy], fill=NAVY, width=1)
    draw.line([cx, cy - r, cx, cy + r], fill=NAVY, width=1)
    draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)


def tag_pill(draw, x, y, label, fill):
    """Small rounded label; returns its width. 26px so it reads at 300px."""
    f = font(SANS_BOLD, 26)
    tw = text_w(draw, label, f)
    pad = 10
    w = int(tw) + 2 * pad
    h = 32
    draw.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=fill)
    draw.text((x + pad, y + 3), label, font=f, fill=PAPER)
    return w


# ------------------------------------------------------------------ content
HERO_HEAD = "RUSSIA TARGETS UKRAINE DAM AND CITIES"
HERO_DECK1 = "At least 12 killed in nationwide attacks."
HERO_DECK2 = "Drone hits crowd at Zaporizhzhia Christmas tree; five hurt."
HERO_TAG = "TOP STORY \u00b7 EUROPE"
HERO_SOURCES = "THE HINDU \u00b7 KYIV INDEPENDENT"

# (scene, source, headline, deck) — all facts verified in
# news-research-1205.md. Headlines fit two lines at 28px in 314px;
# decks fit two lines at 26px bold.
SECONDARIES = [
    ("mine", "AL JAZEERA", "MILITANTS ATTACK PAKISTAN MINE",
     "8 civilians killed; 3 were foreigners."),
    ("tunnel", "SCMP", "26 KILLED IN CHINA TUNNEL FIRE",
     "Truck fire fills tunnel with smoke."),
    ("flag", "BBC", "U.S. EXECUTES FORT HOOD SHOOTER",
     "First military firing squad since 1945."),
]

# (source, headline, deck) — headline one line at 25px, deck one line
# at 24px, in 477px.
BRIEFS = [
    ("AL JAZEERA", "GAMBIA VOTES WITH MARBLES",
     "Barrow seeks a third term."),
    ("CNN", "MI6: 600,000+ MILITARY DEATHS",
     "Russian toll, MI6 estimate."),
]

ALSO = ("ALSO:  GAZA FLOODED  \u00b7  OPENAI & ANTHROPIC FLAG CRYPTO FLAW")


def draw_masthead(draw, y):
    """Title, date, edition lines and rules. Returns y below the block."""
    title = "THE WORLD IN ONE DAY"
    tf = font(SERIF_BOLD, 46)
    draw_centered(draw, y, title, tf, INK)
    globe(draw, MARGIN + 28, y + 23, 24)
    globe(draw, W - MARGIN - 28, y + 23, 24)
    y += 50
    date = "SATURDAY 5 DECEMBER 2026"
    df = font(SERIF_BOLD, 34)
    draw_centered(draw, y, date, df, RED)
    y += 42
    small = font(SANS_BOLD, 15)
    draw.text((MARGIN, y), "THE DAY IN BRIEF", font=small, fill=INK)
    right = "ONE DAY \u00b7 ONE PAGE"
    draw.text((W - MARGIN - text_w(draw, right, small), y), right,
              font=small, fill=INK)
    y += 18
    draw.line([MARGIN, y, W - MARGIN, y], fill=INK, width=4)
    y += 5
    draw.line([MARGIN, y, W - MARGIN, y], fill=INK, width=1)
    return y + 8


def draw_hero_head(draw, y):
    """Hero tag pill, source pill and two-line headline. Returns y below."""
    w1 = tag_pill(draw, MARGIN, y, HERO_TAG, RED)
    tag_pill(draw, MARGIN + w1 + 10, y, HERO_SOURCES, NAVY)
    y += 40
    hf = font(SANS_BOLD, 48)
    lines = wrap(draw, HERO_HEAD, hf, CW)
    assert len(lines) <= 2, f"hero headline overflows 2 lines: {HERO_HEAD}"
    for line in lines:
        draw.text((MARGIN, y), line, font=hf, fill=INK)
        y += 48
    return y


def draw_dam_scene(draw, x, y, w, h):
    """Drawn scene: the Kaniv dam across the Dnipro, winter city behind.

    Flat vector-style shapes only (no noisy textures) so the scene
    stays crisp at 300px. All geometry is fixed; nothing random.
    """
    horizon = y + 145
    # Sky gradient.
    for i in range(h):
        draw.line([x, y + i, x + w, y + i],
                  fill=lerp(SKY_TOP, SKY_BOT, i / max(h - 1, 1)))
    # Pale sun, top right.
    draw.ellipse([x + w - 110, y + 18, x + w - 58, y + 70],
                 fill=(245, 230, 180))
    # Distant city silhouette along the horizon.
    buildings = [(0, 28), (34, 44), (80, 22), (112, 38), (158, 26),
                 (196, 48), (246, 30), (288, 40), (334, 24), (372, 46),
                 (420, 30), (462, 42), (508, 26), (548, 38), (592, 30)]
    for bx, bh in buildings:
        draw.rectangle([x + bx, horizon - bh, x + bx + 30, horizon],
                       fill=CITY)
    # Two smoke columns rising from the city, as stacked puffs.
    for sx in (210, 470):
        for (ew, ey) in ((14, 125), (20, 107), (26, 89)):
            draw.ellipse([x + sx - ew // 2, y + ey, x + sx + ew // 2,
                          y + ey + 18], fill=SMOKE)
    # River band.
    draw.rectangle([x, y + 180, x + w, y + 245], fill=RIVER)
    for ry, rw in ((193, 420), (209, 520), (227, 380)):
        draw.line([x + 40, y + ry, x + 40 + rw, y + ry], fill=RIVER_LT,
                  width=2)
    # The dam: concrete wall across the river, with piers.
    draw.rectangle([x, y + 185, x + w, y + 215], fill=CONCRETE)
    draw.line([x, y + 185, x + w, y + 185], fill=CONCRETE_DK, width=2)
    for px in range(30, w, 45):
        draw.line([x + px, y + 185, x + px, y + 215], fill=CONCRETE_DK,
                  width=4)
    # Powerhouse block on the dam.
    draw.rectangle([x + 430, y + 173, x + 530, y + 215], fill=(150, 150, 142))
    draw.line([x + 430, y + 173, x + 530, y + 173], fill=CONCRETE_DK,
              width=2)
    for wx in (445, 470, 495):
        draw.rectangle([x + wx, y + 187, x + wx + 12, y + 199], fill=CITY)
    # Foreground bank.
    draw.rectangle([x, y + 245, x + w, y + h], fill=(60, 75, 60))
    for tx in (60, 180, 320, 470, 580):
        draw.polygon([(x + tx, y + 245), (x + tx + 6, y + 233),
                      (x + tx + 12, y + 245)], fill=(48, 62, 48))


def draw_ukraine_map(draw, x, y, w, h):
    """Locator map: simplified Ukraine outline, Dnipro, three pins.

    The southern coastline is raised slightly so the BLACK SEA label
    sits clear of the frame with breathing room on all sides.
    """
    draw.rectangle([x, y, x + w, y + h], outline=NAVY, width=2)
    tf = font(SANS_BOLD, 16)
    draw.text((x + 12, y + 10), "UKRAINE \u2014 WHERE IT HAPPENED", font=tf,
              fill=NAVY)
    # Map area below the title.
    mx, my = x + 12, y + 42
    # Simplified Ukraine outline (panel-local, 294 x 210 box).
    outline = [(30, 55), (80, 35), (150, 40), (220, 30), (275, 55),
               (285, 90), (260, 130), (245, 160), (215, 180), (170, 185),
               (130, 178), (90, 168), (45, 150), (15, 100)]
    pts = [(mx + px, my + py) for px, py in outline]
    draw.polygon(pts, fill=(214, 224, 236), outline=NAVY)
    draw.line(pts + [pts[0]], fill=NAVY, width=2)
    # Dnipro river, north to south through the centre.
    river = [(150, 35), (160, 90), (155, 140), (170, 183), (175, 183)]
    rpts = [(mx + px, my + py) for px, py in river]
    draw.line(rpts, fill=RIVER, width=3)
    # Black Sea label under the south coast, clear of the frame.
    sf = font(SANS, 24)
    draw.text((mx + 150, my + 186), "BLACK SEA", font=sf, fill=INK_SOFT)
    # Pins: Kyiv, Kaniv and Zaporizhzhia, all on the Dnipro (Kyiv
    # north, Kaniv middle, Zaporizhzhia south). Labels at 26px so they
    # read at 300px. KYIV sits right of its pin. KANIV and ZAPORIZHZHIA
    # sit above their pins with a fill-coloured halo behind the text,
    # so the river line passes behind the labels instead of crossing
    # the letters (the long ZAPORIZHZHIA label, about 192px at 26px,
    # cannot fit beside an on-river southern pin inside the outline
    # without crossing the river; the halo is the standard cartographic
    # fix). No leader lines.
    lf = font(SANS_BOLD, 26)
    pins = [("KYIV", 165, 75, "right"), ("KANIV", 160, 120, "above"),
            ("ZAPORIZHZHIA", 168, 168, "above_left")]
    for label, px, py, mode in pins:
        cx, cy = mx + px, my + py
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED,
                     outline=PAPER, width=1)
        lw = text_w(draw, label, lf)
        if mode == "right":
            lx, ly = cx + 10, cy - 15
        elif mode == "above":
            lx, ly = cx - lw // 2, cy - 32
        else:  # above_left: label above and left of the pin
            lx, ly = cx - 116, cy - 42
        if mode != "right":
            draw.rectangle([lx - 3, ly - 1, lx + lw + 3, ly + 27],
                           fill=(214, 224, 236))
        draw.text((lx, ly), label, font=lf, fill=INK)


def draw_hero_deck(draw, y):
    """Two hero deck lines, enlarged for 300px legibility. Returns y below."""
    f1 = font(SANS, 30)
    assert len(wrap(draw, HERO_DECK1, f1, CW)) == 1, "hero deck 1 wraps"
    draw.text((MARGIN, y), HERO_DECK1, font=f1, fill=INK_SOFT)
    y += 32
    f2 = font(SANS, 26)
    assert len(wrap(draw, HERO_DECK2, f2, CW)) == 1, "hero deck 2 wraps"
    draw.text((MARGIN, y), HERO_DECK2, font=f2, fill=INK_SOFT)
    return y + 28


def draw_mini_scene(draw, kind, x, y, w, h):
    """Small drawn scene strip for a secondary card (60px tall)."""
    if kind == "mine":
        # Desert mine camp: sand, sun, mesas, headframe silhouette.
        for i in range(h):
            draw.line([x, y + i, x + w, y + i],
                      fill=lerp((235, 220, 190), (210, 180, 130),
                                i / max(h - 1, 1)))
        draw.ellipse([x + w - 46, y + 6, x + w - 22, y + 30],
                     fill=(245, 200, 120))
        for mx0, mw0 in ((150, 70), (230, 84)):
            draw.rectangle([x + mx0, y + 38, x + mx0 + mw0, y + 52],
                           fill=(150, 115, 80))
        draw.line([x + 58, y + h, x + 70, y + 16], fill=CITY, width=4)
        draw.line([x + 106, y + h, x + 94, y + 16], fill=CITY, width=4)
        draw.line([x + 64, y + 42, x + 100, y + 42], fill=CITY, width=3)
        draw.line([x + 70, y + 16, x + 94, y + 16], fill=CITY, width=3)
        draw.ellipse([x + 76, y + 6, x + 88, y + 18], outline=CITY, width=3)
        draw.line([x, y + h - 2, x + w, y + h - 2], fill=(120, 90, 60),
                  width=2)
    elif kind == "tunnel":
        # Tunnel mouth at night: dark arch, orange glow, smoke, road.
        draw.rectangle([x, y, x + w, y + h], fill=(60, 60, 66))
        draw.ellipse([x + 105, y + 2, x + 209, y + h], fill=(15, 15, 18))
        draw.rectangle([x + 105, y + 28, x + 209, y + h], fill=(15, 15, 18))
        draw.ellipse([x + 135, y + 34, x + 179, y + 56], fill=(230, 120, 40))
        draw.ellipse([x + 120, y + 2, x + 150, y + 16], fill=SMOKE)
        draw.ellipse([x + 165, y + 6, x + 190, y + 18], fill=SMOKE)
        draw.rectangle([x, y + h - 10, x + w, y + h], fill=(90, 90, 95))
        for dx in range(10, w, 36):
            draw.line([x + dx, y + h - 5, x + dx + 18, y + h - 5],
                      fill=(240, 240, 230), width=2)
    elif kind == "flag":
        # Base gate with a flag: pale sky, flagpole, gate pillars.
        for i in range(h):
            draw.line([x, y + i, x + w, y + i],
                      fill=lerp((210, 220, 235), (235, 232, 220),
                                i / max(h - 1, 1)))
        draw.line([x + 40, y + 8, x + 40, y + 56], fill=(90, 90, 90),
                  width=3)
        for s in range(7):
            col = RED if s % 2 == 0 else (240, 240, 235)
            draw.rectangle([x + 40, y + 8 + s * 3, x + 95, y + 11 + s * 3],
                           fill=col)
        draw.rectangle([x + 40, y + 8, x + 62, y + 17], fill=NAVY)
        for dx, dy in ((46, 11), (54, 14), (48, 15)):
            draw.ellipse([x + dx, y + dy, x + dx + 2, y + dy + 2],
                         fill=(240, 240, 235))
        draw.rectangle([x + 200, y + 30, x + 215, y + h], fill=CITY)
        draw.rectangle([x + 260, y + 30, x + 275, y + h], fill=CITY)
        draw.rectangle([x + 200, y + 30, x + 275, y + 36], fill=CITY)
        draw.rectangle([x, y + h - 6, x + w, y + h], fill=(120, 120, 110))


def draw_secondary(draw, x, y, w, kind, source, head, deck):
    """One secondary card: mini scene, source pill, headline, deck.

    Headline 28px bold (shrinks to 22px if needed) over at most two
    lines; deck 26px bold over at most two lines, so cards stay legible
    when the page is viewed at 300px.
    """
    draw_mini_scene(draw, kind, x, y, w, 60)
    y += 66
    tag_pill(draw, x, y, source, NAVY)
    y += 38
    hsize = 28
    while hsize > 22 and len(wrap(draw, head, font(SANS_BOLD, hsize), w)) > 2:
        hsize -= 1
    hf = font(SANS_BOLD, hsize)
    lines = wrap(draw, head, hf, w)
    assert len(lines) <= 2, f"secondary headline overflows 2 lines: {head}"
    for line in lines:
        draw.text((x, y), line, font=hf, fill=INK)
        y += 34
    y += 4
    df = font(SANS_BOLD, 26)
    dlines = wrap(draw, deck, df, w)
    assert len(dlines) <= 2, f"secondary deck overflows 2 lines: {deck}"
    for line in dlines:
        draw.text((x, y), line, font=df, fill=INK)
        y += 32


def draw_brief(draw, x, y, w, source, head, deck):
    """One brief card: source pill, one-line headline, one-line deck."""
    tag_pill(draw, x, y, source, NAVY)
    y += 38
    hf = font(SANS_BOLD, 25)
    assert len(wrap(draw, head, hf, w)) == 1, f"brief headline wraps: {head}"
    draw.text((x, y), head, font=hf, fill=INK)
    y += 34
    df = font(SANS, 27)
    assert len(wrap(draw, deck, df, w)) == 1, f"brief deck wraps: {deck}"
    draw.text((x, y), deck, font=df, fill=INK_SOFT)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    y = 20
    y = draw_masthead(draw, y)
    y = draw_hero_head(draw, y)
    y += 6
    scene_w = 640
    map_w = CW - scene_w - 18
    draw_dam_scene(draw, MARGIN, y, scene_w, 254)
    draw_ukraine_map(draw, MARGIN + scene_w + 18, y, map_w, 254)
    y += 254
    y += 8
    y = draw_hero_deck(draw, y)
    draw.line([MARGIN, y, W - MARGIN, y], fill=RULE_SOFT, width=1)
    y += 12
    # Secondary row: three cards, 240px tall.
    gutter = 15
    col_w = (CW - 2 * gutter) // 3
    for i, (kind, source, head, deck) in enumerate(SECONDARIES):
        x = MARGIN + i * (col_w + gutter)
        draw_secondary(draw, x, y, col_w, kind, source, head, deck)
    y += 240
    y += 10
    # Briefs row: two cards, 110px tall.
    brief_w = (CW - gutter) // 2
    for i, (source, head, deck) in enumerate(BRIEFS):
        x = MARGIN + i * (brief_w + gutter)
        draw_brief(draw, x, y, brief_w, source, head, deck)
    y += 110
    y += 8
    # Also-today line (no sources footer in v3+: outlets are credited
    # per story already).
    af = font(SANS_BOLD, 28)
    assert text_w(draw, ALSO, af) <= CW, "ALSO line overflows one line"
    draw_centered(draw, y, ALSO, af, INK_SOFT)
    y += 28
    assert y <= 1022, f"layout overflows the page: y={y}"
    out = Path(__file__).resolve().parent.parent / "assets" / "entry.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG")
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

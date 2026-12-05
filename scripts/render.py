#!/usr/bin/env python3
"""Render the 5 December 2026 front page for make.fun news-image-20261205.

Draws a 1024x1024 newspaper-style summary, "THE WORLD TODAY", for Saturday
5 December 2026: five numbered stories with drawn icons, a stat chip and a
UTC time tag on each kicker line, an "also today" briefs band, and a dated
footer. The day's stories were reported on Friday evening UTC, which is
already Saturday across Asia and the Pacific; the masthead says so.
Output: assets/entry.png next to the repository root.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 48
TEXT_LEFT = 124
TEXT_W = PAGE_W - MARGIN - TEXT_LEFT

PAPER = (249, 245, 237)
INK = (24, 24, 24)
ACCENT = (164, 28, 28)
BADGE_NAVY = (28, 54, 92)
FOOTER_GREY = (112, 105, 94)
HAIRLINE = (181, 172, 155)
WHITE = (255, 255, 255)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

ROW_TOP = 284
ROW_H = 124
ROW_GAP = 8
FOOTER_RULE_Y = 950

MASTHEAD = "THE WORLD TODAY"
DATE_LINE = "SATURDAY  \u00b7  5 DECEMBER 2026"
STRAP = "HAVANA  \u00b7  STRAIT OF HORMUZ  \u00b7  WASHINGTON  \u00b7  LOW EARTH ORBIT  \u00b7  GENEVA"
STRAP_NOTE = "REPORTED FRIDAY EVENING UTC \u2014 SATURDAY 5 DECEMBER ACROSS ASIA & THE PACIFIC"
FOOTER_LINE = (
    "THE WORLD TODAY  \u00b7  SATURDAY, 5 DECEMBER 2026"
    "  \u00b7  FIVE STORIES + FIVE BRIEFS  \u00b7  ALL TIMES UTC"
)

BRIEFS = [
    "FORT HOOD \u00b7 Court clears Saturday firing-squad execution of Nidal Hasan, first US military execution since 1961.",
    "BRUSSELS \u00b7 EU sends Ukraine \u20ac1.79bn for drones and SAMP/T air defence.  GREENBELT \u00b7 John Bolton: six months, $2.25m fine.",
    "BEIRUT \u00b7 Hezbollah 'Friday of Rage'; grenade wounds 3 soldiers.  GAZA \u00b7 Floods swamp 67 camps; 5,000 families hit.",
]

STORIES = [
    {
        "bar": (176, 84, 20),
        "icon": "plane",
        "kicker": "HAVANA  \u00b7  AMERICAS  \u00b7  FRI 15:55 UTC",
        "stat": "40 MIN",
        "headline": "Leaflet plane buzzes Havana, Cuba cries foul",
        "summary": (
            "A lone pilot rains free-elections leaflets on the capital "
            "for 40 minutes; Cuba scrambles a jet, cries 'flagrant "
            "violation'; Washington denies a role."
        ),
    },
    {
        "bar": (164, 28, 28),
        "icon": "mine",
        "kicker": "STRAIT OF HORMUZ  \u00b7  ENERGY  \u00b7  FRI 18:14 UTC",
        "stat": "2ND DRONE",
        "headline": "US destroys second Iranian mine-laying drone",
        "summary": (
            "CENTCOM says it struck a second IRGC mine-laying sea drone "
            "in a week; Iran says three tankers hit mines, as 4,000-plus "
            "ships transit under US guard."
        ),
    },
    {
        "bar": (28, 54, 92),
        "icon": "chip",
        "kicker": "WASHINGTON  \u00b7  TECHNOLOGY  \u00b7  FRI 13:57 UTC",
        "stat": "3 HOURS",
        "headline": "Trump backs Nvidia chief: 'nothing criminal'",
        "summary": (
            "A day after a bruising three-hour Senate grilling over "
            "chips smuggled to China, Trump calls Jensen Huang 'Babe "
            "Ruth' and urges the hearings to end."
        ),
    },
    {
        "bar": (70, 60, 140),
        "icon": "satellite",
        "kicker": "LOW EARTH ORBIT  \u00b7  SPACE  \u00b7  FRI 16:55 UTC",
        "stat": "SHIYAN-33",
        "headline": "China fired satellite weapon at missile: report",
        "summary": (
            "Reuters reports Shiyan-33 fired a projectile at an "
            "Earth-launched missile in late October, a first known test "
            "of its kind; whether it hit is unclear."
        ),
    },
    {
        "bar": (30, 120, 80),
        "icon": "pawn",
        "kicker": "GENEVA  \u00b7  SPORT  \u00b7  FRI 14:00 UTC",
        "stat": "5.5\u20133.5",
        "headline": "Sindarov holds two-point lead after wild Game 9",
        "summary": (
            "Gukesh's all-out gamble nearly backfires before Sindarov "
            "lets the win slip in time trouble; the Uzbek challenger "
            "leads with five games left."
        ),
    },
]


def load_font(path, size):
    return ImageFont.truetype(path, size)


def text_width(draw, text, font):
    left, _top, right, _bottom = draw.textbbox((0, 0), text, font=font)
    return right - left


def fit_font(draw, path, text, max_width, largest, smallest):
    """Largest size from largest down to smallest whose text fits max_width."""
    for size in range(largest, smallest - 1, -1):
        font = load_font(path, size)
        if text_width(draw, text, font) <= max_width:
            return font
    return load_font(path, smallest)


def wrap_summary(draw, text, font, max_lines=2):
    """Greedy word wrap to TEXT_W, ellipsising anything past max_lines."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(draw, trial, font) <= TEXT_W:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
            if len(lines) >= max_lines:
                break
    if len(lines) < max_lines and current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
    placed = " ".join(lines).split()
    if len(placed) < len(words):
        last = lines[-1] if lines else ""
        while last and text_width(draw, last + "\u2026", font) > TEXT_W:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = last + "\u2026"
    return lines


def draw_icon_plane(draw, cx, cy, colour):
    # Small propeller plane in profile, leaflets fluttering below it.
    draw.polygon(
        [(cx - 24, cy + 3), (cx + 12, cy - 5), (cx + 26, cy), (cx + 14, cy + 6), (cx - 20, cy + 8)],
        fill=colour,
    )
    draw.polygon([(cx - 22, cy + 3), (cx - 28, cy - 10), (cx - 14, cy - 7)], fill=colour)
    draw.polygon([(cx - 4, cy + 6), (cx + 6, cy + 6), (cx - 6, cy + 16)], fill=colour)
    draw.polygon([(cx + 2, cy - 4), (cx + 10, cy - 4), (cx + 4, cy - 12)], fill=colour)
    draw.line([cx + 26, cy - 8, cx + 26, cy + 8], fill=colour, width=3)
    draw.ellipse([cx + 2, cy - 3, cx + 9, cy + 3], fill=WHITE)
    for dx, dy in ((-16, 18), (-5, 22), (6, 18), (15, 23)):
        draw.rectangle([cx + dx, cy + dy, cx + dx + 4, cy + dy + 5], fill=colour)


def draw_icon_mine(draw, cx, cy, colour):
    # Naval mine: spiked sphere over wave lines.
    r = 13
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        x1 = cx + int(r * math.cos(rad))
        y1 = cy - 4 + int(r * math.sin(rad))
        x2 = cx + int((r + 7) * math.cos(rad))
        y2 = cy - 4 + int((r + 7) * math.sin(rad))
        draw.line([x1, y1, x2, y2], fill=colour, width=3)
    draw.ellipse([cx - r, cy - 4 - r, cx + r, cy - 4 + r], fill=colour)
    draw.ellipse([cx - 4, cy - 8, cx + 2, cy - 2], fill=WHITE)
    for row, yy in enumerate((cy + 18, cy + 25)):
        pts = []
        for step in range(0, 49, 4):
            pts.append((cx - 24 + step, yy + (3 if (step // 4 + row) % 2 else -3)))
        draw.line(pts, fill=colour, width=2)


def draw_icon_chip(draw, cx, cy, colour):
    # Microchip: square body, pins on four sides, inner die.
    half = 13
    draw.rectangle([cx - half, cy - half, cx + half, cy + half], outline=colour, width=3)
    draw.rectangle([cx - 6, cy - 6, cx + 6, cy + 6], fill=colour)
    for offset in (-9, -3, 3, 9):
        draw.line([cx + offset, cy - half - 7, cx + offset, cy - half], fill=colour, width=3)
        draw.line([cx + offset, cy + half, cx + offset, cy + half + 7], fill=colour, width=3)
        draw.line([cx - half - 7, cy + offset, cx - half, cy + offset], fill=colour, width=3)
        draw.line([cx + half, cy + offset, cx + half + 7, cy + offset], fill=colour, width=3)


def draw_icon_satellite(draw, cx, cy, colour):
    # Satellite with two solar panels on an orbit arc.
    draw.arc([cx - 26, cy - 8, cx + 26, cy + 22], start=200, end=340, fill=colour, width=2)
    draw.rectangle([cx - 24, cy - 16, cx - 9, cy - 6], fill=colour)
    draw.rectangle([cx + 9, cy - 16, cx + 24, cy - 6], fill=colour)
    draw.rectangle([cx - 7, cy - 18, cx + 7, cy - 2], fill=colour)
    draw.line([cx, cy - 2, cx, cy + 4], fill=colour, width=3)
    draw.arc([cx - 6, cy + 2, cx + 6, cy + 12], start=20, end=160, fill=colour, width=2)
    draw.ellipse([cx + 16, cy + 14, cx + 20, cy + 18], fill=colour)


def draw_icon_pawn(draw, cx, cy, colour):
    # Chess pawn: ball head, collar, tapered body, plinth.
    draw.ellipse([cx - 7, cy - 22, cx + 7, cy - 8], fill=colour)
    draw.rectangle([cx - 10, cy - 8, cx + 10, cy - 3], fill=colour)
    draw.polygon([(cx - 8, cy - 3), (cx + 8, cy - 3), (cx + 12, cy + 12), (cx - 12, cy + 12)], fill=colour)
    draw.rectangle([cx - 14, cy + 12, cx + 14, cy + 18], fill=colour)


ICON_DRAWERS = {
    "plane": draw_icon_plane,
    "mine": draw_icon_mine,
    "chip": draw_icon_chip,
    "satellite": draw_icon_satellite,
    "pawn": draw_icon_pawn,
}


def draw_masthead(draw):
    draw.rectangle([0, 0, PAGE_W, 10], fill=ACCENT)
    mast_font = load_font(SERIF_BOLD, 64)
    draw.text((PAGE_W // 2, 32), MASTHEAD, font=mast_font, fill=INK, anchor="ma")
    date_font = load_font(SANS_BOLD, 26)
    draw.text((PAGE_W // 2, 108), DATE_LINE, font=date_font, fill=ACCENT, anchor="ma")
    strap_font = load_font(SANS, 16)
    draw.text((PAGE_W // 2, 142), STRAP, font=strap_font, fill=FOOTER_GREY, anchor="ma")
    note_font = fit_font(draw, SANS_BOLD, STRAP_NOTE, PAGE_W - 2 * MARGIN, 15, 11)
    draw.text((PAGE_W // 2, 164), STRAP_NOTE, font=note_font, fill=INK, anchor="ma")

    brief_head = load_font(SANS_BOLD, 16)
    draw.text((MARGIN, 188), "ALSO TODAY", font=brief_head, fill=ACCENT)
    for row, brief in enumerate(BRIEFS):
        brief_font = fit_font(draw, SANS, brief, PAGE_W - 2 * MARGIN, 15, 11)
        draw.text((MARGIN, 208 + row * 19), brief, font=brief_font, fill=INK)

    draw.rectangle([MARGIN, 268, PAGE_W - MARGIN, 271], fill=INK)
    draw.rectangle([MARGIN, 274, PAGE_W - MARGIN, 275], fill=INK)


def draw_story(draw, index, story, top):
    bar_colour = story["bar"]
    draw.rectangle([MARGIN, top + 4, MARGIN + 8, top + ROW_H - 4], fill=bar_colour)

    badge_cx, badge_cy, badge_r = 88, top + 30, 24
    draw.ellipse(
        [badge_cx - badge_r, badge_cy - badge_r, badge_cx + badge_r, badge_cy + badge_r],
        fill=BADGE_NAVY,
    )
    number_font = load_font(SERIF_BOLD, 25)
    draw.text((badge_cx, badge_cy), str(index), font=number_font, fill=WHITE, anchor="mm")

    ICON_DRAWERS[story["icon"]](draw, 88, top + 88, bar_colour)

    kicker_font = load_font(SANS_BOLD, 18)
    draw.text((TEXT_LEFT, top + 2), story["kicker"], font=kicker_font, fill=ACCENT)

    stat_font = load_font(SANS_BOLD, 25)
    draw.text((PAGE_W - MARGIN, top + 2), story["stat"], font=stat_font, fill=bar_colour, anchor="ra")

    headline_font = fit_font(draw, SERIF_BOLD, story["headline"], TEXT_W, 30, 22)
    draw.text((TEXT_LEFT, top + 27), story["headline"], font=headline_font, fill=INK)

    summary_font = load_font(SANS, 20)
    lines = wrap_summary(draw, story["summary"], summary_font)
    for offset, line in enumerate(lines):
        draw.text((TEXT_LEFT, top + 66 + offset * 25), line, font=summary_font, fill=INK)


def draw_footer(draw):
    draw.rectangle([MARGIN, FOOTER_RULE_Y, PAGE_W - MARGIN, FOOTER_RULE_Y + 2], fill=INK)
    footer_font = load_font(SANS, 18)
    draw.text((PAGE_W // 2, 960), FOOTER_LINE, font=footer_font, fill=FOOTER_GREY, anchor="ma")


def main():
    image = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(image)
    draw_masthead(draw)
    for position, story in enumerate(STORIES):
        top = ROW_TOP + position * (ROW_H + ROW_GAP)
        draw_story(draw, position + 1, story, top)
        if position < len(STORIES) - 1:
            sep_y = top + ROW_H + ROW_GAP // 2
            draw.line([MARGIN, sep_y, PAGE_W - MARGIN, sep_y], fill=HAIRLINE, width=1)
    draw_footer(draw)

    repo_root = Path(__file__).resolve().parent.parent
    out_path = repo_root / "assets" / "entry.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, format="PNG", optimize=True)
    size = out_path.stat().st_size
    print(f"{out_path} {size} bytes")


if __name__ == "__main__":
    main()

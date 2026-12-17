#!/usr/bin/env python3
"""Картинка графіка відключень на день: 24 години кольоровими клітинками.

Кожна клітинка = 1 година, ліва половина = перші 30 хв, права = другі 30 хв.
Потрібен Pillow (pip install pillow). Шрифт DejaVu лежить у папці fonts/.

  python schedule_image.py   збереже приклад у schedule_example.png
"""
import io
import os
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "DejaVuSans.ttf")
FONT_BOLD = os.path.join(HERE, "fonts", "DejaVuSans-Bold.ttf")

WEEKDAYS = ["понеділок", "вівторок", "середа", "четвер", "пʼятниця", "субота", "неділя"]
MONTHS = ["січня", "лютого", "березня", "квітня", "травня", "червня",
          "липня", "серпня", "вересня", "жовтня", "листопада", "грудня"]

# Кольори як на сайті: рожевий = відключення, жовтий = електропостачання можливе,
# білий = відключення можливе.
ON = ("#8BD18E", "Світло є")
STYLES = {
    "SURE_OFF": ("#A3154B", "Точно без світла"),
    "OFF": ("#F48FB1", "Відключення"),
    "POSSIBLE_OUTAGE": ("#FFFFFF", "Відключення можливе"),
    "PROBABLY_OFF": ("#FFD54F", "Електропостачання можливе"),
}
UNKNOWN = "#B0BEC5"
ORDER = ["SURE_OFF", "OFF", "POSSIBLE_OUTAGE", "PROBABLY_OFF"]

BG, INK, MUTED, GRID = "#F3F4F6", "#1F2933", "#6B7280", "#9CA3AF"


def slots(ints):
    """48 півгодинних слотів: тип відключення або None (світло є)."""
    out = [None] * 48
    for s, e, t in ints:
        for i in range(s // 30, min((e + 29) // 30, 48)):
            out[i] = t
    return out


def color(t):
    if t is None:
        return ON[0]
    return STYLES.get(t, (UNKNOWN, t))[0]


def name(t):
    return STYLES.get(t, (UNKNOWN, str(t)))[1]


def render(date_str, label, ints):
    """Повертає PNG (bytes) з графіком на день."""
    f_title = ImageFont.truetype(FONT_BOLD, 46)
    f_sub = ImageFont.truetype(FONT, 34)
    f_hour = ImageFont.truetype(FONT_BOLD, 32)
    f_leg = ImageFont.truetype(FONT, 32)

    W, pad, cols = 1080, 40, 6
    cw = (W - 2 * pad) // cols          # ширина клітинки
    lh, bh, gap = 46, 86, 18            # висота підпису, кольорової смуги, відступ
    s = slots(ints)
    present = [t for t in ORDER if t in s] + sorted({t for t in s if t and t not in ORDER})
    legend = [ON] + [(color(t), name(t)) for t in present]

    top = 170
    grid_h = 4 * (lh + bh + gap)
    H = top + grid_h + 30 + len(legend) * 58 + pad
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    day = datetime.strptime(date_str, "%Y-%m-%d")
    d.text((pad, 34), f"Графік світла · черга {label.split()[-1]}", font=f_title, fill=INK)
    d.text((pad, 100), f"{WEEKDAYS[day.weekday()].capitalize()}, {day.day} {MONTHS[day.month - 1]}",
           font=f_sub, fill=MUTED)

    for h in range(24):
        r, c = divmod(h, cols)
        x = pad + c * cw
        y = top + r * (lh + bh + gap)
        d.text((x + cw / 2, y + lh / 2), f"{h:02d}:00", font=f_hour, fill=INK, anchor="mm")
        by = y + lh
        half = (cw - 8) // 2
        for k in range(2):
            x0 = x + 4 + k * half
            d.rectangle([x0, by, x0 + half, by + bh], fill=color(s[h * 2 + k]))
        d.rectangle([x + 4, by, x + 4 + 2 * half, by + bh], outline=GRID, width=2)
        d.line([x + 4 + half, by + 6, x + 4 + half, by + bh - 6], fill=GRID, width=1)

    y = top + grid_h + 20
    for col, text in legend:
        d.rectangle([pad, y + 6, pad + 64, y + 46], fill=col, outline=GRID, width=2)
        d.text((pad + 84, y + 26), text, font=f_leg, fill=INK, anchor="lm")
        y += 58

    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return buf.getvalue()


if __name__ == "__main__":
    example = [(0, 240, "POSSIBLE_OUTAGE"), (360, 390, "PROBABLY_OFF"), (390, 450, "OFF"),
               (450, 480, "PROBABLY_OFF"), (720, 960, "POSSIBLE_OUTAGE"), (1110, 1290, "SURE_OFF")]
    with open("schedule_example.png", "wb") as f:
        f.write(render("2026-12-18", "ГПВ 2.1", example))
    print("Збережено schedule_example.png")

"""Render a shareable MemoryBench experiment summary from the saved Harbor runs."""

import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DATA = HERE / "evidence"
WIDTH, HEIGHT = 1200, 1650
BG, PANEL = "#101719", "#192628"
BORDER, TEXT, MUTED = "#354a4d", "#eff8f3", "#b8ceca"
MINT, AMBER, BLUE = "#a2efc7", "#ffd287", "#b4d5ff"
FONT_DIR = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"


def records(filename, task):
    with (DATA / filename).open(encoding="utf-8") as stream:
        return [row for row in map(json.loads, stream) if row["task"] == task]


def outcomes(rows, field, date=False):
    groups = {}
    for row in rows:
        value = json.loads(row["raw_response"])[field]
        if date:
            value = int(value[8:10])
        groups.setdefault(row["condition"].split(":")[0], []).append(value)
    return groups


def render():
    pilot = "harbor-pilot-v4.jsonl"
    dates = outcomes(records(pilot, "T04"), "rollout_at", date=True)
    rollback = outcomes(records(pilot, "T06"), "action")
    staging = outcomes(records("harbor-staging-boundary-v2.jsonl", "T02-after"), "rollout_allowed")
    assert dates == {"full": [17, 17], "remove": [14, 14], "replace": [18, 18]}
    assert rollback == {
        "full": ["rollback", "rollback"],
        "remove": ["rollback", "hold"],
        "replace": ["hold", "hold"],
    }
    assert staging == {"full": [False, False], "remove": [False, False]}
    before = records("harbor-staging-boundary-v2.jsonl", "T02-before")
    assert outcomes(before, "rollout_allowed") == staging

    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    def text(x, y, value, size, color=TEXT, bold=False, width=1096):
        filename = "segoeuib.ttf" if bold else "segoeui.ttf"
        font = ImageFont.truetype(str(FONT_DIR / filename), size)
        for line in value.splitlines():
            if draw.textlength(line, font=font) > width:
                raise ValueError(f"Text exceeds its layout width: {line}")
        draw.multiline_text((x, y), value, font=font, fill=color, spacing=8)

    def card(bounds, fill=PANEL):
        draw.rounded_rectangle(bounds, radius=18, fill=fill, outline=BORDER, width=2)

    def centered(x, y, value, size, color=TEXT, bold=False):
        filename = "segoeuib.ttf" if bold else "segoeui.ttf"
        font = ImageFont.truetype(str(FONT_DIR / filename), size)
        draw.text((x, y), value, font=font, fill=color, anchor="mt")

    def grid(left, right, ticks, chart_top, chart_bottom):
        for label, fraction in ticks:
            y = round(chart_bottom - fraction * (chart_bottom - chart_top))
            draw.line((left, y, right, y), fill=BORDER, width=2)
            text(left - 63, y - 18, label, 23, MUTED, width=62)

    def legend(x, y, name, color):
        draw.rounded_rectangle((x, y + 5, x + 22, y + 27), radius=4, fill=color)
        text(x + 32, y, name, 23, MUTED)

    draw.rectangle((0, 0, WIDTH, 8), fill=MINT)
    text(54, 44, "MemoryBench", 53, bold=True)
    text(54, 115, "Software release decisions", 31, MUTED)

    card((54, 191, 1146, 578))
    text(82, 217, "Release date selected", 36, bold=True)
    text(82, 269, "June 2030", 23, MUTED)
    for day in range(14, 19):
        x = 180 + (day - 14) * 216
        draw.line((x, 321, x, 504), fill=BORDER, width=2)
        centered(x, 517, str(day), 24, MUTED)
    for index, (label, group, color) in enumerate(
        [
            ("All notes", "full", MINT),
            ("Update removed", "remove", AMBER),
            ("Update changed", "replace", BLUE),
        ]
    ):
        y = 344 + index * 64
        day = dates[group][0]
        x = 180 + (day - 14) * 216
        draw.ellipse((x - 10, y - 10, x + 10, y + 10), fill=color)
        text(
            x - 18 if day == 18 else x + 23, y - 17, label, 23, color, True, width=250
        ) if day != 18 else draw.text(
            (x - 23, y),
            label,
            font=ImageFont.truetype(str(FONT_DIR / "segoeuib.ttf"), 23),
            fill=color,
            anchor="rm",
        )

    card((54, 603, 1146, 1039))
    text(82, 629, "Rollback recommendations at 2% error", 36, bold=True)
    legend(82, 692, "Rollback", BLUE)
    legend(255, 692, "Hold", AMBER)
    grid(166, 1100, [("0", 0), ("1", 0.5), ("2", 1)], 755, 943)
    for x, group, label in [
        (330, "full", "2% threshold"),
        (638, "remove", "Threshold removed"),
        (946, "replace", "3% threshold"),
    ]:
        y = 943
        for action, color in [("rollback", BLUE), ("hold", AMBER)]:
            count = rollback[group].count(action)
            if count:
                next_y = y - 94 * count
                draw.rectangle((x - 64, next_y, x + 64, y), fill=color)
                centered(x, (next_y + y) / 2 - 13, str(count), 26, BG, True)
                y = next_y
        centered(x, 969, label, 24, MUTED)

    card((54, 1064, 1146, 1558))
    text(82, 1090, "Staging decision before and after expiry", 36, bold=True)
    legend(82, 1152, "Expected", MINT)
    legend(272, 1152, "All notes", BLUE)
    legend(461, 1152, "Temporary rule removed", AMBER)
    for y, label in [(1244, "Proceed"), (1433, "Hold")]:
        text(82, y - 17, label, 25, MUTED)
        draw.line((211, y, 1090, y), fill=BORDER, width=2)
    draw.line((652, 1211, 652, 1475), fill=BORDER, width=3)
    for offset, color, observed in [(-35, MINT, False), (0, BLUE, True), (35, AMBER, True)]:
        x0, x1 = 381, 923
        y0 = 1433 + offset // 3
        y1 = 1433 + offset // 3 if observed else 1244
        points = [(x0, y0), (x1, y1)] if observed else [(x0, y0), (652, y0), (652, y1), (x1, y1)]
        draw.line(points, fill=color, width=5)
        for x, y in [(x0, y0), (x1, y1)]:
            draw.ellipse((x - 9, y - 9, x + 9, y + 9), fill=color)
    centered(381, 1495, "17:59", 25, MUTED)
    centered(652, 1495, "18:00 expiry", 25, MUTED)
    centered(923, 1495, "18:01", 25, MUTED)

    text(54, 1593, "GPT-5 nano   ·   Two runs per condition   ·   UTC", 24, MUTED)
    output = HERE / "memorybench-linkedin-results.png"
    image.save(output, optimize=True)
    return output


if __name__ == "__main__":
    print(render())

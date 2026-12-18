# ruff: noqa
"""Draft mockup: the app's icon in each palette, to pick the one the system shows. Not for merging:
python drafts/palettes/icons.py from the repo root. The icon is scripts/app_icon.py's own drawing."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import app_icon  # noqa: E402
import sheet as S  # noqa: E402
from PySide6.QtCore import QRectF  # noqa: E402
from PySide6.QtGui import QGuiApplication, QImage  # noqa: E402

P, R = S.P, S.R
LEAST = 1.8  # white bars on the tile: what today's icon has at its palest, its cyan


def stops(name):
    """The palette's three stops, one too pale for the white bars deepened until they show."""
    out = []
    for h in P.STOPS[name][:3]:
        L, C, H = P.lch(h)
        C = (
            C if name == "Mono" else max(C, 0.11)
        )  # a pale cream or straw deepened goes grey without it
        c = h
        while P.ratio("#ffffff", c) < LEAST:
            L -= 0.004
            c = P.from_lch(L, C, H)
        out.append(c)
    return out


def app(p, name, x, y, s):
    app_icon.STOPS = tuple(zip((0.0, 0.55, 1.0), stops(name)))
    p.drawImage(QRectF(x, y, s, s), QImage.fromData(app_icon.png(round(s * S.SCALE))))


OTHERS = ("#3b82f6", "#64748b", "#f59e0b", "#10b981", "#e5e7eb")


def others(p, x, y, s, gap, glyphs=("folders", "song", "tag", "globe", "gear")):
    """Plain stand-ins for other programs' icons, the app's own place left third."""
    i = 0
    for c in OTHERS:
        if i == 2:
            i += 1
        R.rect(p, x + i * (s + gap), y, s, s, s * 0.3, c)
        i += 1
    return x + 2 * (s + gap)


def draw(p):
    S.use("Neon")
    R.rect(p, 0, 0, S.W, 730, 0, "bg")
    R.text(p, 24, 14, "The app's icon in each palette", 18, "text", 700, h=28)
    R.text(
        p,
        24,
        42,
        "large, on a dark taskbar, on a light Dock, and at its smallest (16 pixels) on both",
        12.5,
        "muted",
        h=20,
    )
    gap = 14
    cw, ch = (S.W - 48 - 2 * gap) / 3, 200
    for i, n in enumerate(S.NAMES):
        x, y = 24 + (i % 3) * (cw + gap), 76 + (i // 3) * (ch + gap)
        R.rect(p, x, y, cw, ch, 14, "surface", "border")
        app(p, n, x + 18, y + 18, 128)
        R.text(p, x + 18, y + 156, n, 15, "text", 700, h=24)
        if n == "Neon":
            R.text(p, x + 18 + R.tw(n, 15, 700) + 10, y + 157, "today's", 12, "muted", h=22)
        bx, bw = x + 164, cw - 164 - 18
        R.rect(p, bx, y + 18, bw, 48, 8, "#1b1f2a", "borderStrong")
        ax = others(p, bx + (bw - 6 * 28 - 5 * 8) / 2, y + 28, 28, 8)
        app(p, n, ax, y + 28, 28)
        R.rect(p, bx, y + 78, bw, 60, 16, "#dfe4ee")
        s = 32
        ax = others(p, bx + (bw - 6 * s - 5 * 4) / 2, y + 92, s, 4)
        app(p, n, ax, y + 92, s)
        half = (bw - 10) / 2
        for k, (bg, fg) in enumerate((("#1b1f2a", "#eceef4"), ("#f7f8fa", "#14161c"))):
            hx = bx + k * (half + 10)
            R.rect(p, hx, y + 150, half, 32, 7, bg, "borderStrong")
            app(p, n, hx + 10, y + 158, 16)
            R.text(p, hx + 33, y + 150, "MusiKata", 11.5, fg, 600, h=32)


if __name__ == "__main__":
    QGuiApplication(sys.argv[:1])
    for n in S.NAMES:
        print(n, stops(n), [a == b for a, b in zip(stops(n), P.STOPS[n])])
    S.save("P15-app-icons", draw, 730)

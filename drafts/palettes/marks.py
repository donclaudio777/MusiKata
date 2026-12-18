# ruff: noqa
"""Draft mockup: the marks on the accent, dark (A) and near white as today (B), in the dark theme. Not for
merging: python drafts/palettes/marks.py from the repo root."""

import sys

import sheet as S
from PySide6.QtCore import QRectF
from PySide6.QtGui import QGuiApplication, QImage, QPainter

R, P = S.R, S.P
MARK = ["text"]


def toggle(p, x, y, on=True):
    R.rect(p, x, y, 36, 20, 10, "accent" if on else "borderStrong")
    knob = "bg" if on and MARK[0] == "bg" else "#ffffff"
    R.rect(p, x + (18 if on else 2), y + 2, 16, 16, 8, knob)


R.toggle = toggle
_text = R.text


def text(p, x, y, s, size, color="text", *a, **kw):
    """The chosen band's number is the one 4 drawn in a handle: the mark's colour in place of near white."""
    if s == "4" and color in ("text", "#ffffff", "bg"):
        color = MARK[0]
    return _text(p, x, y, s, size, color, *a, **kw)


R.text = text
X, Y, PW, PH = 229, 55, 822, 570  # the equalizer's panel in its screen
HEIGHT = 690


def draw(p):
    S.use("Ember")
    R.rect(p, 0, 0, S.W, HEIGHT, 0, "bg")
    _text(p, 24, 14, "Marks on the accent, dark theme, Ember", 18, "text", 700, h=28)
    w = (S.W - 48 - 16) / 2
    ways = (
        ("A", "Dark, as the ticks are", "bg"),
        ("B", "Near white, as today", "text"),
    )
    for i, (letter, what, mark) in enumerate(ways):
        x = 24 + i * (w + 16)
        MARK[0] = mark
        _text(p, x, 54, f"{letter}  {what}", 15, "text", 700, h=24)
        k = w / PW
        screen = QImage(S.W * 2, S.H * 2, QImage.Format_RGB32)
        q = QPainter(screen)
        q.setRenderHints(p.renderHints())
        q.scale(2, 2)
        R.rect(q, 0, 0, S.W, S.H, 0, "bg")
        R.n05_equalizer(q)
        q.end()
        p.drawImage(QRectF(x, 86, w, PH * k), screen, QRectF(X * 2, Y * 2, PW * 2, PH * 2))
        y = 86 + PH * k + 14
        R.rect(p, x, y, w, HEIGHT - y - 20, 12, "surface", "border")
        p.save()
        p.translate(x + 24, y + 22)
        p.scale(2.6, 2.6)
        R.toggle(p, 0, 4, True)
        R.toggle(p, 50, 4, False)
        R.rect(p, 106, 0, 28, 28, 14, "accent", "accentHi", 1.4)
        _text(p, 106, 0, "4", 12.5, mark, 700, w=28, h=28, align="center")
        R.rect(p, 150, 6, 16, 16, 4.5, "accent")
        R.icon(p, "check", 158, 14, 13, "bg", 2.2)
        p.restore()
        for at, lab in ((0, "on"), (130, "off"), (262, "chosen band"), (385, "a tick, today")):
            _text(p, x + 24 + at, y + 104, lab, 11.5, "muted", h=16)


if __name__ == "__main__":
    QGuiApplication(sys.argv[:1])
    S.save("P21-marks-on-accent", draw, HEIGHT)

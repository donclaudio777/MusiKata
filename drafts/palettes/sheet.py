# ruff: noqa
"""Draft mockups: the colour palettes and Settings' picker for them. Not for merging:
python drafts/palettes/sheet.py [filter ...] from the repo root."""

import inspect
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "docs/mockups/src")]
import palettes as P  # noqa: E402
import render as R  # noqa: E402
from PySide6.QtCore import QPointF, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QImage, QLinearGradient, QPainter, QPen  # noqa: E402

OUT = Path(os.environ.get("MOCKUP_OUT", HERE))
W, H, SCALE = R.W, R.H, 2
BASE = dict(R.C)
BRAND = {"cyan": "#22d3ee", "accent": "#a78bfa", "pink": "#f472b6"}
LIGHT = {
    "bg": "#f7f8fa",
    "side": "#eef0f4",
    "surface": "#ffffff",
    "raised": "#ffffff",
    "hover": "#e3e6ee",
    "border": "#dde1e8",
    "borderStrong": "#c3c8d3",
    "text": "#14161c",
    "muted": "#545b6b",
    "faint": "#5c6373",
    "ok": "#047857",
    "warn": "#b45309",
    "err": "#be123c",
    "errSoft": "#fde8ec",
    "warnSoft": "#fdf3dc",
    "okSoft": "#d9f2e6",
    "star": "#d97706",
    "input": "#ffffff",
    "#c9cdd8": "#2b2f3a",
    "#0b0d11": "#e9ebf0",
}
NAMES = list(P.STOPS)
WHAT = {
    "Neon": "today's, the default",
    "Ocean": "aqua, blue, indigo",
    "Aurora": "mint, teal, violet",
    "Forest": "straw, green, deep teal",
    "Volt": "red, blue, deep blue",
    "Brass": "cream, gold, bronze",
    "Ember": "yellow, orange, red",
    "Sunset": "violet, pink, apricot",
    "Mono": "white, silver, slate",
}


def mix(a, b, t):
    return P.hexa([x + (y - x) * t for x, y in zip(P.rgb(a), P.rgb(b))])


def use(name, light=False):
    """Every colour the renderer asks for, from here on, as `name` has it."""
    R.C.clear()
    R.C.update(BASE)
    pal = P.palette(name)[1 if light else 0]
    R.C.update(pal)
    if light:
        R.C.update(LIGHT)
    if (
        name != "Neon"
    ):  # the few violets render.py writes out: the primary button and the dark backdrops
        s = pal["accentSoft"]
        R.C.update(
            {
                "#6d28d9": pal["primaryA"],
                "#7c3aed": pal["primaryB"],
                "#2b2450": s,
                "#141027": mix("#0b0c12", s, 0.28),
                "#16112b": mix("#0b0c12", s, 0.32),
                "#0c0b14": mix("#0b0c12", s, 0.06),
            }
        )


_grad = R.grad


def grad(x1, y1, x2, y2, stops):
    if len(stops) == 3 and stops[1][0] == 0.55:  # the app's own mark keeps its colours
        stops = [(t, BRAND[c]) for t, c in stops]
    return _grad(x1, y1, x2, y2, stops)


R.grad = grad


def remade(fn, *changes):
    """A renderer function with parts of its source changed, put back in its place."""
    src = inspect.getsource(fn)
    for old, new in changes:
        assert src.count(old) == 1, (fn.__name__, old, src.count(old))
        src = src.replace(old, new)
    exec(src, R.__dict__)
    return R.__dict__[fn.__name__]


# the 3D analyzers run from the first stop to the accent, as the app's do (NowPlayingView.qml: front, back)
_top = R.np_top
R.np_top = lambda p, lab, menu=False, **kw: _top(
    p, lab, **kw
)  # the picker closed, so all of the figure shows
R.viz_menu = lambda *a, **kw: None
HUE = (
    "c = QColor.fromHsvF((0.52 + 0.33 * z) % 1.0, 0.75, 1.0 - 0.45 * z)",
    "c = theme_colour(z * 0.5).darker(round(100 + 70 * z))",
)
remade(R.analyzer_3d, HUE)
remade(R.mini_analyzer, HUE)


# ---------------------------------------------------------------- the picker
def swatch(p, name, cx, cy, r=12, chosen=False, hover=False, light=False):
    pal = P.palette(name)[1 if light else 0]
    g = QLinearGradient(cx - r, cy, cx + r, cy)
    for t, k in ((0, "cyan"), (0.5, "accent"), (1, "pink")):
        g.setColorAt(t, QColor(pal[k]))
    if chosen or hover:
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(R.col("text" if chosen else "borderStrong"), 2))
        p.drawEllipse(QPointF(cx, cy), r + 4, r + 4)
    p.setPen(Qt.NoPen)
    p.setBrush(g)
    p.drawEllipse(QPointF(cx, cy), r, r)


def strip(p, name, x, y, w, h):
    pal = P.palette(name)[0]
    R.rect(
        p,
        x,
        y,
        w,
        h,
        h / 2,
        _grad(x, 0, x + w, 0, [(0, pal["cyan"]), (0.5, pal["accent"]), (1, pal["pink"])]),
    )


PITCH = 34


def swatches(p, right, cy, chosen, hover=None):
    """A: one round swatch a palette, the chosen ringed and named beside them."""
    x0 = right - 16 - PITCH * (len(NAMES) - 1)
    for i, n in enumerate(NAMES):
        swatch(p, n, x0 + i * PITCH, cy, chosen=n == chosen, hover=n == hover)
    R.text(p, x0 - 30 - 100, cy - 10, chosen, 12.5, "text", 600, w=100, h=20, align="right")
    if hover:
        hx = x0 + NAMES.index(hover) * PITCH
        TIP[:] = [hx, cy, hover]  # drawn last, over the row under it


def dropdown(p, right, cy, chosen, is_open=True):
    """B: a button with the chosen palette's strip and name, opening a list of them all."""
    w = 196
    x = right - w
    R.rect(p, x, cy - 16, w, 32, 8, "input", "accent" if is_open else "border")
    strip(p, chosen, x + 12, cy - 5, 48, 10)
    R.text(p, x + 72, cy - 16, chosen, 12.5, "text", 600, h=32)
    R.icon(p, "chev_down", x + w - 18, cy, 12, "muted")
    if not is_open:
        return
    mh = 12 + 30 * len(NAMES)
    R.shadow(p, x, cy + 22, w, mh, 10)
    R.rect(p, x, cy + 22, w, mh, 10, "raised", "borderStrong")
    for i, n in enumerate(NAMES):
        yy = cy + 28 + i * 30
        if n == "Volt":
            R.rect(p, x + 6, yy, w - 12, 30, 7, "hover")
        strip(p, n, x + 16, yy + 10, 48, 10)
        R.text(p, x + 76, yy, n, 12.5, "text", 600 if n == chosen else 400, h=30)
        if n == chosen:
            R.icon(p, "check", x + w - 22, yy + 15, 13, "accentHi", 2)


def cards(p, x, y, w, chosen):
    """C: a card a palette with a small waveform, in two rows of five, under the row's words."""
    gap = 10
    cw, ch = (w - 4 * gap) / 5, 70
    for i, n in enumerate(NAMES):
        cx, cy = x + (i % 5) * (cw + gap), y + (i // 5) * (ch + gap)
        on = n == chosen
        R.rect(p, cx, cy, cw, ch, 10, "input", "accent" if on else "border", 1.8 if on else 1)
        pal = P.palette(n)[0]
        keep = {k: R.C[k] for k in ("cyan", "accent", "pink")}
        R.C.update({k: pal[k] for k in keep})
        R.waveform(p, cx + 12, cy + 8, cw - 24, 30, 0.75, seed=11)
        R.C.update(keep)
        R.text(p, cx + 12, cy + 44, n, 12, "text" if on else "muted", 600, h=18)
        if on:
            R.icon(p, "check", cx + cw - 18, cy + 53, 12, "accentHi", 2)


CHOSEN = ["Neon"]  # the palette the Settings screen shows chosen, and the swatch under the pointer
HOVER = [None]
TIP = []
SUB = "The visualizations, progress, buttons and selection."
R.pal_row = lambda p, cx, cw: lambda v: swatches(p, cx + cw, v + 23, CHOSEN[0], HOVER[0])
_src = inspect.getsource(R.s05_settings_appearance)
_at = _src.index('    _h = row(yy, "Analyzer bands"')
_src = (
    _src[:_at]
    + f'    _h = row(yy, "Colour palette", "{SUB}", pal_row(p, cx, cw), 400); yy += _h\n'
    + _src[_at:]
)
_src = _src[: _src.index("    tip_y = yy")].replace(
    "new=True); yy", "new=False); yy"
)  # the rest scrolls below
_src += (
    '    row(yy, "Open on double-click", "A click selects a folder, album, artist or genre; a double click '
    'opens it", switch, 36)\n    rect(p, x + w - 12, y + 70, 4, 600, 2, "borderStrong")\n'
)
exec(_src.replace("def s05_settings_appearance", "def settings_palette"), R.__dict__)


# ---------------------------------------------------------------- the sheets
def inset(p, x, y, w, name, fn, label, light=False):
    """A whole 1280 x 800 screen in a palette, `w` wide, its label under it."""
    k = w / W
    p.save()
    R.clip_round(p, x, y, w, H * k, 8)
    p.translate(x, y)
    p.scale(k, k)
    use(name, light)
    R.rect(p, 0, 0, W, H, 0, "bg")
    fn(p)
    p.restore()
    use(name)
    R.rect(p, x, y, w, H * k, 8, None, "borderStrong")
    R.text(p, x, y + H * k + 6, label, 12, "muted", 600, h=18)


TILES = (
    ("Waveform", lambda p: R.n01_now_waveform(p)),
    ("3D analyzer", lambda p: R.n02_now_3d(p)),
    ("Radial wave", lambda p: R.n13_now_radial_wave(p)),
    ("Cymatic", lambda p: R.n18_now_cymatic(p)),
    ("Equalizer", lambda p: R.n05_equalizer(p)),
    ("Mini players", lambda p: R.m01_mini_players(p)),
    ("Albums, two selected", lambda p: R.l01_albums_select(p)),
    ("Songs, editing four", lambda p: R.l03_songs_bulk(p)),
)
SHEET_H = 946


def palette_sheet(name):
    def draw(p):
        use(name)
        R.rect(p, 0, 0, W, SHEET_H, 0, "bg")
        pal = P.palette(name)[0]
        tx = 24 + R.text(p, 24, 18, name, 26, "text", 700, h=36)
        R.text(p, tx + 14, 26, WHAT[name], 14, "muted", h=24)
        sw = (
            ("Start", "cyan"),
            ("Accent", "accent"),
            ("End", "pink"),
            ("Link", "accentHi"),
            ("Selection", "accentSoft"),
            ("Button", "primaryB"),
            ("Progress", "progress"),
        )
        x = W - 24 - len(sw) * 104
        for lab, k in sw:
            R.rect(p, x, 20, 28, 28, 7, pal[k], "borderStrong")
            R.text(p, x + 35, 18, lab, 11, "text", 600, h=16)
            R.text(p, x + 35, 34, pal[k], 10.5, "muted", h=16, mono=True)
            x += 104
        gap = 16
        cw = (W - 48 - 2 * gap) / 3
        ch = cw * H / W + 30 + 10
        for i, (lab, fn) in enumerate(TILES):
            inset(p, 24 + (i % 3) * (cw + gap), 72 + (i // 3) * ch, cw, name, fn, lab)
        inset(
            p,
            24 + 2 * (cw + gap),
            72 + 2 * ch,
            cw,
            name,
            lambda q: R.l01_albums_select(q),
            "Albums, light theme",
            True,
        )

    return draw


def parts(p, x, y, w, h, name, light=False):
    """One palette at a glance: its waveform, rays, progress, and the controls that take the accent."""
    use(name, light)
    R.rect(p, x, y, w, h, 14, "surface", "border")
    tx = x + 18 + R.text(p, x + 18, y + 12, name, 16, "text", 700, h=24)
    R.text(p, tx + 10, y + 14, WHAT[name], 12, "muted", h=22)
    R.waveform(p, x + 18, y + 46, w - 190, 88, 0.72, seed=11, bar=3, gap=1.6)
    R.radial_analyzer(p, x + w - 84, y + 96, 26, 34, "wave", bands=72, gap=6, k=0.6)
    ry = y + 150
    R.rect(p, x + 18, ry, w - 190, 4, 2, "borderStrong")
    R.rect(p, x + 18, ry, (w - 190) * 0.55, 4, 2, "progress")
    by = y + h - 50
    bx = x + 18
    R.button(p, bx, by, "Play all", "primary", w=84, h=32)
    R.toggle(p, bx + 98, by + 6, True)
    R.checkbox(p, bx + 148, by + 8, False)
    R.rect(p, bx + 148, by + 8, 16, 16, 4.5, "accent")
    R.icon(p, "check", bx + 156, by + 16, 13, "bg", 2.2)
    cx = bx + 178
    cx += R.chip(p, cx, by + 4, "Electronic", "text", "accentSoft", 24, border="accent") + 10
    R.text(p, cx, by, "Find online…", 12.5, "accentHi", 600, h=32)


def glance(light=False):
    def draw(p):
        use("Neon", light)
        R.rect(p, 0, 0, W, H, 0, "bg")
        R.text(
            p,
            24,
            14,
            "The palettes, " + ("light" if light else "dark") + " theme",
            18,
            "text",
            700,
            h=28,
        )
        gap = 14
        cw, ch = (W - 48 - 2 * gap) / 3, (H - 56 - 20 - 2 * gap) / 3
        for i, n in enumerate(NAMES):
            parts(p, 24 + (i % 3) * (cw + gap), 56 + (i // 3) * (ch + gap), cw, ch, n, light)
        use("Neon")

    return draw


def picker(name, hover=None):
    def draw(p):
        use(name)
        CHOSEN[0], HOVER[0] = name, hover
        TIP.clear()
        R.settings_palette(p)
        if TIP:
            hx, cy, words = TIP
            R.tooltip(p, hx - 12, cy + 22, words)
            R.pointer(p, hx + 3, cy + 3)

    return draw


def options(p):
    """The picker three ways, as the rows of Settings › Appearance under Theme."""
    use("Neon")
    R.rect(p, 0, 0, W, H, 0, "bg")
    ways = (
        (
            "A",
            "Swatches",
            "every palette in sight, one click; the chosen one's name beside them",
            160,
        ),
        ("B", "List", "names and strips in a list; two clicks, and the row stays small", 400),
        ("C", "Cards", "each palette on a small waveform; pushes the rows under it down", 300),
    )
    cw = 636
    y = 22
    # A and C at the left, B at the right with room for its list
    for (letter, nm, what, h), (x, y) in zip(ways, ((24, 70), (24, 290), (24, 70))):
        if letter == "B":
            x, w = 24 + 660, W - 48 - 660
            y, h = 70, 440
        else:
            w = cw
            y = 70 if letter == "A" else 330
        R.text(p, x, y - 42, f"{letter}  {nm}", 16, "text", 700, h=22)
        R.text(p, x, y - 19, what, 12, "muted", w=w, h=16)
        R.rect(p, x, y + 6, w, h, 14, "surface", "border")
        ix, iw = x + 22, w - 44
        ty = y + 22
        R.text(p, ix, ty, "Theme", 13.5, "text", 600)
        R.text(
            p,
            ix,
            ty + 22,
            "Match system follows the system's light or dark."
            if letter != "B"
            else "Match system follows the system's.",
            12,
            "muted",
            w=iw - 240,
        )
        sw = sum(R.tw(o, 12, 600) + 24 for o in ("Match system", "Dark", "Light")) + 6
        R.seg_ctl(p, ix + iw - sw, ty + 8, ("Match system", "Dark", "Light"), 1, 30)
        R.line(p, ix, ty + 54, ix + iw, ty + 54, "border")
        ty += 62
        R.text(p, ix, ty, "Colour palette", 13.5, "text", 600)
        R.para(
            p, ix, ty + 22, 236 if letter == "A" else 250 if letter == "B" else iw, SUB, 12, "muted"
        )
        if letter == "A":
            swatches(p, ix + iw, ty + 23, "Neon")
        elif letter == "B":
            dropdown(p, ix + iw, ty + 23, "Neon")
        else:
            cards(p, ix, ty + 48, iw, "Neon")


SHEETS = {
    "P1-settings-palette": (picker("Neon", "Sunset"), H),
    "P2-settings-palette-sunset": (picker("Sunset"), H),
    "P3-picker-options": (options, 656),
    "P4-palettes-dark": (glance(), H),
    "P5-palettes-light": (glance(True), H),
}
SHEETS |= {f"P{6 + i}-{n.lower()}": (palette_sheet(n), SHEET_H) for i, n in enumerate(NAMES[1:])}
SHEETS["P14-neon-today"] = (palette_sheet("Neon"), SHEET_H)


def save(name, fn, h):
    img = QImage(W * SCALE, h * SCALE, QImage.Format_RGB32)
    img.fill(QColor(BASE["bg"]))
    p = QPainter(img)
    p.setRenderHints(
        QPainter.Antialiasing | QPainter.TextAntialiasing | QPainter.SmoothPixmapTransform
    )
    p.scale(SCALE, SCALE)
    fn(p)
    p.end()
    img.save(str(OUT / f"{name}.png"))  # every colour kept: the colours are what is looked at
    print(name, (OUT / f"{name}.png").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    QGuiApplication(sys.argv[:1])
    for name, (fn, h) in SHEETS.items():
        if len(sys.argv) < 2 or any(f in name for f in sys.argv[1:]):
            save(name, fn, h)

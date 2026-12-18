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
SHOWN = ["Neon"]  # the palette in use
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
    "Neon": "cyan, violet, pink: today's",
    "Ocean": "aqua, blue, indigo",
    "Cobalt": "sky, blue, ultramarine",
    "Twilight": "blue, indigo, purple",
    "Amethyst": "lilac, purple, deep violet",
    "Aurora": "mint, teal, violet",
    "Forest": "straw, green, deep teal",
    "Volt": "red, blue, deep blue",
    "Brass": "cream, gold, bronze",
    "Ember": "yellow, orange, red: the default",
    "Sunset": "violet, pink, apricot",
    "Mono": "white, silver, slate",
}


def mix(a, b, t):
    return P.hexa([x + (y - x) * t for x, y in zip(P.rgb(a), P.rgb(b))])


def use(name, light=False):
    """Every colour the renderer asks for, from here on, as `name` has it."""
    SHOWN[0] = name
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
    if (
        len(stops) == 3 and stops[1][0] == 0.55
    ):  # the app's own mark: its icon in the palette, the same in both themes
        stops = [(t, c) for (t, _), c in zip(stops, P.icon_stops(SHOWN[0]))]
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
COLS, GAP, CARD_H = 6, 10, 70


def cards(p, x, y, w, chosen, hover=None):
    """A card a palette with a small waveform, in two rows of six, under the row's words. Returns
    the cards' height and where the pointer is, if it is on one."""
    cw, at = (w - (COLS - 1) * GAP) / COLS, None
    for i, n in enumerate(NAMES):
        cx, cy = x + (i % COLS) * (cw + GAP), y + (i // COLS) * (CARD_H + GAP)
        on = n == chosen
        edge = "accent" if on else "borderStrong" if n == hover else "border"
        R.rect(
            p, cx, cy, cw, CARD_H, 10, "hover" if n == hover else "input", edge, 1.8 if on else 1
        )
        pal = P.palette(n)[0]
        keep = {k: R.C[k] for k in ("cyan", "accent", "pink")}
        R.C.update({k: pal[k] for k in keep})
        R.waveform(p, cx + 12, cy + 8, cw - 24, 30, 0.75, seed=11)
        R.C.update(keep)
        R.text(p, cx + 12, cy + 44, n, 12, "text" if on or n == hover else "muted", 600, h=18)
        if on:
            R.icon(p, "check", cx + cw - 16, cy + 53, 12, "accentHi", 2)
        if n == hover:
            at = (cx + cw * 0.62, cy + 34)
    rows = -(-len(NAMES) // COLS)
    return rows * CARD_H + (rows - 1) * GAP, at


CHOSEN = ["Ember"]  # the palette the Settings screen shows chosen, and the card under the pointer
HOVER = [None]
POINTER = []
SUB = "The visualizations, progress, buttons and selection."


def pal_row(p, cx, cw, yy):
    R.text(p, cx, yy, "Colour palette", 13.5, "text", 600)
    R.text(p, cx, yy + 22, SUB, 12, "muted")
    h, at = cards(p, cx, yy + 48, cw, CHOSEN[0], HOVER[0])
    POINTER[:] = [at] if at else []
    h += 48 + 14
    R.line(p, cx, yy + h, cx + cw, yy + h, "border")
    return h + 8


R.pal_row = pal_row
_src = inspect.getsource(R.s05_settings_appearance)
_src = _src[: _src.index("    tip_y = yy")].replace("new=True); yy", "new=False); yy")
_at = _src.index('    _h = row(yy, "Analyzer bands"')
_src = _src[:_at] + "    yy += pal_row(p, cx, cw, yy)\n" + _src[_at:]
_at = _src.index("    yy = y + 110\n")  # the rows past the dialog's foot are scrolled to
_src = _src[:_at] + "    p.save(); p.setClipRect(QRectF(x, y + 60, w, h - 62))\n" + _src[_at:]
_src += '    p.restore()\n    rect(p, x + w - 12, y + 70, 4, 480, 2, "borderStrong")\n'
exec(_src.replace("def s05_settings_appearance", "def settings_palette"), R.__dict__)


# ---------------------------------------------------------------- Genres
remade(
    R.g01_genres,
    ('f"{n} songs · {a} albums", 12, "muted"', 'f"{n} songs · {a} albums", 12, "#c9cdd8"'),
)
GENRES = list(R.GENRES)


def genres(name, light=False):
    """The Genres view in a palette, its tiles in the palette's eight."""

    def draw(p):
        use(name, light)
        t = P.tiles(name, light)
        R.GENRES = [(g, n, a, t[i % 8]) for i, (g, n, a, _) in enumerate(GENRES)]
        R.rect(p, 0, 0, W, H, 0, "bg")
        R.g01_genres(p)

    return draw


def eight(p, name, x, y, w, light):
    """A palette's eight tiles, as the view draws them, on the theme's own ground."""
    use(name, light)
    R.rect(p, x, y, w, 126, 10, "bg", "borderStrong")
    gap = 8
    tw = (w - 20 - 3 * gap) / 4
    for i, c in enumerate(P.tiles(name, light)):
        tx, ty = x + 10 + (i % 4) * (tw + gap), y + 10 + (i // 4) * (49 + gap)
        g = _grad(tx, ty, tx + tw, ty, [(0, R.col(c, 0.30)), (1, R.col(c, 0.06))])
        R.rect(p, tx, ty, tw, 49, 9, g, R.col(c, 0.35))
        R.text(p, tx + 9, ty + 7, GENRES[i][0], 10.5, "text", 700, w=tw - 12, h=16)
        R.text(p, tx + 9, ty + 24, f"{GENRES[i][1]} songs", 9.5, "#c9cdd8", w=tw - 12, h=16)


GENRES_H = 72 + 12 * 166 + 10


def genre_tiles(p):
    use("Neon")
    R.rect(p, 0, 0, W, GENRES_H, 0, "bg")
    R.text(p, 24, 14, "The Genres tiles in each palette", 18, "text", 700, h=28)
    R.text(
        p,
        24,
        42,
        "its eight colours, then the tiles in the dark and the light theme",
        12.5,
        "muted",
        h=20,
    )
    for k, n in enumerate(NAMES):
        y = 72 + k * 166
        use(n)
        R.text(p, 24, y + 4, n, 16, "text", 700, h=24)
        for i, c in enumerate(P.tiles(n)):
            R.rect(p, 24 + (i % 4) * 34, y + 38 + (i // 4) * 34, 28, 28, 7, c, "borderStrong")
        w = (W - 24 - 180 - 24 - 12) / 2
        eight(p, n, 204, y, w, False)
        eight(p, n, 204 + w + 12, y, w, True)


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


GLANCE_H = 56 + 4 * 232 + 3 * 14 + 20


def glance(light=False):
    def draw(p):
        use("Neon", light)
        R.rect(p, 0, 0, W, GLANCE_H, 0, "bg")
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
        cw, ch = (W - 48 - 2 * gap) / 3, 232
        for i, n in enumerate(NAMES):
            parts(p, 24 + (i % 3) * (cw + gap), 56 + (i // 3) * (ch + gap), cw, ch, n, light)
        use("Neon")

    return draw


def picker(name, hover=None):
    def draw(p):
        use(name)
        CHOSEN[0], HOVER[0] = name, hover
        R.settings_palette(p)
        for at in POINTER:
            R.pointer(p, *at)

    return draw


# each palette's sheet keeps its number; P3 (the picker three ways) is in this branch's history
NUMBER = {
    n: i
    for i, n in enumerate(
        ("Ocean", "Aurora", "Forest", "Volt", "Brass", "Ember", "Sunset", "Mono"), 6
    )
}
NUMBER |= {"Cobalt": 16, "Twilight": 17, "Amethyst": 18}
SHEETS = {
    "P1-settings-palette": (picker("Ember", "Sunset"), H),
    "P2-settings-palette-sunset": (picker("Sunset"), H),
    "P4-palettes-dark": (glance(), GLANCE_H),
    "P19-genres-tiles": (genre_tiles, GENRES_H),
    "P20-genres-ember": (genres("Ember"), H),
    "P5-palettes-light": (glance(True), GLANCE_H),
}
SHEETS |= {f"P{i}-{n.lower()}": (palette_sheet(n), SHEET_H) for n, i in NUMBER.items()}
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

"""Draft mockups: a cymatic visualization, sand on a round plate gathering on the lines that stay
still as the music shakes it. Not for merging: python sheet.py [filter …] from the repo root."""
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.environ.get("MOCKUP_SRC", str(Path.cwd() / "docs/mockups/src")))
import plate  # noqa: E402
import render as R  # noqa: E402
from render import *  # noqa: E402,F401,F403

OUT = Path(os.environ.get("MOCKUP_OUT", HERE))

# The twelve figures, one a pitch class, simplest first: [(n, m, weight, phase)], n the lines
# through the middle, m the rings, two modes near the same pitch mixed as a real plate mixes them.
FIG = {
    "C": [(0, 2, 1, 0), (4, 1, 0.8, 0)],
    "C♯": [(3, 1, 1, 0), (0, 2, 0.6, 0)],
    "D": [(4, 1, 1, 0), (1, 2, 0.5, 0.2)],
    "D♯": [(2, 2, 1, 0), (5, 1, 0.8, 0)],
    "E": [(2, 1, 1, 0), (6, 1, 0.6, 0)],
    "F": [(6, 1, 1, 0), (2, 2, 0.6, 0)],
    "F♯": [(3, 2, 1, 0), (7, 1, 0.7, 0)],
    "G": [(0, 3, 1, 0), (6, 1, 0.9, 0)],
    "G♯": [(1, 3, 1, 0), (9, 1, 0.6, 0)],
    "A": [(5, 2, 1, 0), (1, 3, 0.6, 0)],
    "A♯": [(6, 2, 1, 0), (2, 3, 0.7, 0)],
    "B": [(3, 3, 1, 0), (7, 2, 0.8, 0)],
}
_cache = {}


def sand(note, count, seed=4, steps=500, jitter=0.012, start=None, z=None):
    key = (note, count, seed, steps, jitter, start is None)
    if start is None and key in _cache:
        return _cache[key]
    rng = np.random.default_rng(seed)
    z = plate.field(FIG[note]) if z is None else z
    pts = plate.settle(plate.scatter(count, rng) if start is None else start, z, steps, rng, jitter=jitter)
    if start is None:
        _cache[key] = pts
    return pts


def grain_colour(x, y, alpha):
    """Mirrored round the plate as the radial rings are: cyan at the top to pink at the foot."""
    t = math.atan2(x, -y)
    c = theme_colour(abs(t) / math.pi)
    c.setAlphaF(alpha)
    return c


GRAINS = ((0.75, 0.55), (1.0, 0.9), (1.35, 0.8))   # grain sizes (times `size`) and brightness, mixed as sand is


def draw_sand(p, cx, cy, rad, pts, size=1.3, alpha=1.0, buckets=36):
    t = np.abs(np.arctan2(pts[:, 0], -pts[:, 1])) / math.pi
    b = np.minimum((t * buckets).astype(int), buckets - 1)
    kind = np.arange(len(pts)) % len(GRAINS)
    for k in range(buckets):
        for g, (gs, ga) in enumerate(GRAINS):
            sel = pts[(b == k) & (kind == g)]
            if not len(sel):
                continue
            c = theme_colour((k + 0.5) / buckets)
            c.setAlphaF(alpha * ga)
            p.setPen(QPen(c, size * gs, Qt.SolidLine, Qt.RoundCap))
            p.drawPoints(QPolygonF([QPointF(cx + x * rad, cy + y * rad) for x, y in sel]))


def plate_disc(p, cx, cy, rad, square=False):
    """The plate: a faint disc with a soft glow in the middle and a thin rim."""
    g = QRadialGradient(cx, cy, rad)
    g.setColorAt(0, col("accent", 0.10)); g.setColorAt(0.7, col("accent", 0.05)); g.setColorAt(1, col("cyan", 0.03))
    if square:
        rect(p, cx - rad, cy - rad, 2 * rad, 2 * rad, rad * 0.06, g, col("#ffffff", 0.07))
    else:
        p.setPen(QPen(col("#ffffff", 0.07), 1)); p.setBrush(g); p.drawEllipse(QPointF(cx, cy), rad, rad)


def draw_lines(p, cx, cy, rad, note, grid=481):
    """Style B: the still lines themselves, drawn as glowing curves (no grains)."""
    z = plate.field(FIG[note], grid)
    g = np.linspace(-1, 1, grid)
    X, Y = np.meshgrid(g, g)
    inside = np.hypot(X, Y) <= 0.99
    t = np.abs(np.arctan2(X, -Y)) / math.pi
    cols = np.array([theme_colour(v).getRgbF()[:3] for v in np.linspace(0, 1, 64)])
    rgb = cols[np.minimum((t * 63).round().astype(int), 63)]
    a = (np.exp(-(z / 0.035) ** 2) + 0.2 * np.exp(-(z / 0.1) ** 2)) * inside
    a = np.clip(a, 0, 1)
    img = np.dstack([rgb * a[..., None], a]) * 255   # premultiplied
    arr = np.ascontiguousarray(img.astype(np.uint8))
    q = QImage(arr.data, grid, grid, grid * 4, QImage.Format_RGBA8888_Premultiplied).copy()
    p.drawImage(QRectF(cx - rad, cy - rad, 2 * rad, 2 * rad), q)


def cym_icon(p, cx, cy, size=15, color="muted"):
    """The picker's icon: the plate's rim and a four-lobed figure inside."""
    s = size / 20.0
    p.save(); p.translate(cx - 10 * s, cy - 10 * s); p.scale(s, s)
    p.setPen(QPen(col(color), 1.7, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)); p.setBrush(Qt.NoBrush)
    p.drawEllipse(QPointF(10, 10), 8.6, 8.6)
    ts = [k / 64 * 2 * math.pi for k in range(64)]
    p.drawPolygon(QPolygonF([QPointF(10 + (4.3 + 1.3 * math.cos(4 * t)) * math.sin(t),
                                     10 - (4.3 + 1.3 * math.cos(4 * t)) * math.cos(t)) for t in ts]))
    p.restore()


_icon = R.icon


def icon(p, name, cx, cy, size=18, color="muted", sw=1.7):
    if name == "cymatic":
        return cym_icon(p, cx, cy, size, color)
    return _icon(p, name, cx, cy, size, color, sw)


R.icon = icon
R.VIZ = (("Waveform", "wave"), ("3D analyzer", "cube"), None,
         ("Radial breath", "radial_breath"), ("Radial wave", "radial_wave"), ("Radial scope", "radial_scope"),
         ("Radial ripple", "radial_ripple"), None, ("Cymatic", "cymatic"), None, ("No visualization", "nowave"))
R.VIZ_ICON = dict(v for v in R.VIZ if v)


UNIT = 300          # the figure's own radius in the full window, px: inside it the flower, beyond it the rings
DENSITY = 0.053     # grains a square px, as C1's round plate had them


def open_sand(note, vw, vh, seed=4):
    """The rimless figure (#172 B) over a vw x vh view: the grains in plate units, and the box."""
    ax, ay = vw / 2 / UNIT, vh / 2 / UNIT
    key = ("open", note, vw, vh)
    if key not in _cache:
        rows = 241
        cols = int(rows * ax / ay)
        z = plate.open_field(FIG[note], ax, ay, cols, rows)
        rng = np.random.default_rng(seed)
        count = int(DENSITY * vw * vh)
        start = np.c_[rng.uniform(-ax, ax, count), rng.uniform(-ay, ay, count)]
        _cache[key] = plate.settle(start, z, 500, rng, box=(ax, ay))
    return _cache[key]


def open_backdrop(p, cx, cy, vh):
    g = QRadialGradient(cx, cy, vh * 0.75)
    g.setColorAt(0, col("accent", 0.09)); g.setColorAt(1, col("accent", 0.0))
    p.setPen(Qt.NoPen); p.setBrush(g); p.drawEllipse(QPointF(cx, cy), vh * 0.75, vh * 0.75)


def c1_now_playing(p, menu=False):
    """Now Playing with Cymatic (B): the round figure with no rim, rippling out to the view's edges;
    the song's card and the gear's box over it; `menu`, the picker open."""
    window(p)
    vh = H - R.BAR_H
    R.radial_backdrop(p, vh)
    cx, cy = W / 2, vh / 2
    open_backdrop(p, cx, cy, vh)
    p.save(); p.setClipRect(QRectF(0, 0, W, vh))
    draw_sand(p, cx, cy, UNIT, open_sand("A", W, vh), 1.5)
    p.restore()
    window_buttons(p)
    np_top(p, "Cymatic", menu=menu)
    np_song_card(p)
    R.np_gear_box(p, "Grains: 48,000", tw("Grains: 48,000", 12) + 62)
    if menu:
        viz_menu(p, "Cymatic")
    nowbar(p, np_open=True)


STYLES = (("A", "Sand", "grains gather on the lines that stay still; on a change they scatter and drift to the new ones"),
          ("B", "Lines", "the still lines drawn as glowing curves; on a change one figure fades into the next"),
          ("C", "Sand in the rays", "the radial analyzers' rays round a smaller plate, the sand in the ring's place"),
          ("D", "Square plate", "the classic Chladni plate: square, its figures straighter and more geometric"))


def c2_styles(p):
    R.radial_backdrop(p, H)
    for i, (letter, name, what) in enumerate(STYLES):
        ox, oy = (i % 2) * W / 2, (i // 2) * H / 2
        if i % 2: line(p, ox, 0, ox, H, "border")
        if i // 2: line(p, 0, oy, W, oy, "border")
        cx, cy, rad = ox + W / 4, oy + H / 4 + 22, 148
        if letter == "A":
            plate_disc(p, cx, cy, rad); draw_sand(p, cx, cy, rad, sand("F♯", 7000), 1.3)
        elif letter == "B":
            plate_disc(p, cx, cy, rad); draw_lines(p, cx, cy, rad, "F♯")
        elif letter == "C":
            r_in = 92
            keep = R.inner_ring
            R.inner_ring = lambda *a, **k: None
            radial_analyzer(p, cx, cy, r_in, 52, "wave", gap=10)
            R.inner_ring = keep
            draw_sand(p, cx, cy, r_in - 4, sand("F♯", 3200), 1.1)
        else:
            rng = np.random.default_rng(5)
            z = plate.square_field(3, 5)
            pts = plate.settle(plate.scatter(7000, rng, True), z / np.abs(z).max(), 500, rng, square=True)
            rs = rad * 0.86
            plate_disc(p, cx, cy, rs, square=True); draw_sand(p, cx, cy, rs, pts, 1.3)
        text(p, ox + 20, oy + 14, f"{letter}  {name}", 15, "text", 700)
        text(p, ox + 20, oy + 36, what, 12, "muted", w=W / 2 - 40)


def c3_figures(p):
    """The twelve figures, one a pitch class: the strongest note picks the figure."""
    R.radial_backdrop(p, H)
    text(p, 32, 20, "One figure a note", 17, "text", 700)
    text(p, 32, 46, "The strongest pitch class picks the figure, simplest at C; a song in one key keeps "
         "coming back to the same few, and a chord change redraws it.", 12.5, "muted", w=W - 64)
    cw, ch = (W - 64) / 6, (H - 100) / 2
    for i, note in enumerate(FIG):
        ox, oy = 32 + (i % 6) * cw, 88 + (i // 6) * ch
        cx, cy, rad = ox + cw / 2, oy + ch / 2 - 6, min(cw, ch) / 2 - 22
        plate_disc(p, cx, cy, rad)
        draw_sand(p, cx, cy, rad, sand(note, 4200), 1.1)
        text(p, ox, oy + ch - 30, note, 15, "text", 700, w=cw, align="center")


def c4_change(p):
    """A chord change, C to F, frame by frame: the figure holds, a beat scatters it, the grains
    drift to the new figure's lines and settle."""
    R.radial_backdrop(p, H)
    text(p, 32, 20, "A chord change, C to F", 17, "text", 700)
    text(p, 32, 46, "The grains never jump: they're shaken off the old lines and slide to the new ones, "
         "so the figure always moves with the music, never flickers.", 12.5, "muted", w=W - 64)
    rng = np.random.default_rng(9)
    zc, zf = plate.field(FIG["C"]), plate.field(FIG["F"])
    a = sand("C", 5000)
    kick = a + rng.normal(0, 0.08, a.shape)
    r = np.hypot(kick[:, 0], kick[:, 1]); kick[r > 0.99] *= (0.99 / r[r > 0.99])[:, None]
    mid = plate.settle(kick, zf, 7, rng, rate=0.006, jitter=0.02)
    late = plate.settle(mid, zf, 22, rng, rate=0.008, jitter=0.016)
    done = plate.settle(late, zf, 400, rng)
    frames = (("0.0 s", "on C, settled", a), ("0.1 s", "the beat shakes it", kick),
              ("0.3 s", "drifting to F", mid), ("0.6 s", "nearly there", late), ("1.0 s", "on F, settled", done))
    cw = (W - 64) / 5
    for i, (when, what, pts) in enumerate(frames):
        cx, cy, rad = 32 + cw * (i + 0.5), H / 2 + 10, cw / 2 - 14
        plate_disc(p, cx, cy, rad)
        draw_sand(p, cx, cy, rad, pts, 1.1)
        text(p, cx - cw / 2, cy + rad + 22, when, 14, "text", 700, w=cw, align="center")
        text(p, cx - cw / 2, cy + rad + 44, what, 12, "muted", w=cw, align="center")
        if i < 4:
            R.icon(p, "chev_right", cx + cw / 2, cy, 14, "faint")


MINI_WHOLE = 96     # the radial layouts' whole radius: ring 45, gap 8, rays to 39 (M05)


def radial_cymatic_disc(p, cx, cy, note="D♯"):
    """The Radial cymatic disc (#172): the plate half the whole's radius, its sand in the ring's
    place, the radial layouts' 72 rays round it (M05's sizes)."""
    rp, gap = MINI_WHOLE * 0.5, 6
    keep = R.inner_ring
    R.inner_ring = lambda *a, **k: None
    radial_analyzer(p, cx, cy, rp, MINI_WHOLE - rp - gap - 3, "wave", bands=72, gap=gap, k=0.75)
    R.inner_ring = keep
    plate_disc(p, cx, cy, rp - 1)
    draw_sand(p, cx, cy, rp - 1, sand(note, 2000, jitter=0.009), 0.8)


def mini_radial_cymatic(p, x, y, w=264, h=320):
    """The Radial cymatic layout, laid out as the other radial layouts (M05)."""
    mini_window(p, x, y, w, h, 22, "side")
    cx = x + w / 2
    radial_cymatic_disc(p, cx, y + 108)
    R.mini_chrome(p, x, y, w)
    text(p, x, y + 208, "Signal Fires", 16, "text", 700, w=w, align="center")
    text(p, x, y + 232, "Lumen Drift · Glass Harbor", 12, "muted", w=w, align="center")
    lx, lw = x + 28, w - 56
    rect(p, lx, y + 261, lw, 2, 1, "borderStrong")
    rect(p, lx, y + 261, lw * 0.38, 2, 1, grad(lx, 0, lx + lw * 0.38, 0, [(0, "cyan"), (0.6, "accent"), (1, "pink")]))
    R.mini_controls(p, y + 290, (cx - 76, cx - 40, cx, cx + 40, cx + 76, cx + 110), r=18)


def c7_mini(p):
    """Radial cymatic beside Radial wave at the same size, and its disc twice as large."""
    R.desktop(p)
    x1, x2, x3, y0 = 96, 400, 744, 200
    R.mini_label(p, x1, y0 - 28, None, "Radial wave", "for comparison (M05)", 264)
    R.mini_radial(p, x1, y0, "wave")
    R.mini_label(p, x2, y0 - 28, None, "Radial cymatic", "sand in the ring, rays round it", 264)
    mini_radial_cymatic(p, x2, y0)
    R.mini_label(p, x3, y0 - 28, None, "Radial cymatic", "its disc at twice the size", 440)
    zw = 440
    rect(p, x3, y0, zw, zw, 22, "side", "border")
    p.save()
    p.translate(x3 + zw / 2, y0 + zw / 2); p.scale(2, 2)
    radial_cymatic_disc(p, 0, 0)
    p.restore()


def c6_at_rest(p):
    """Now Playing at rest: only the figure, the bar slid away, the view the whole window, the
    figure its size at the middle; the thin progress line."""
    window(p)
    R.radial_backdrop(p, H)
    open_backdrop(p, W / 2, H / 2, H)
    draw_sand(p, W / 2, H / 2, UNIT, open_sand("G", W, H), 1.5)
    R.rest_progress(p)


SHEETS = {
    "C1-now-playing-cymatic": c1_now_playing,
    "C2-cymatic-picker": lambda p: c1_now_playing(p, menu=True),
    "C3-cymatic-styles": c2_styles,
    "C4-cymatic-figures": c3_figures,
    "C5-cymatic-chord-change": c4_change,
    "C6-cymatic-at-rest": c6_at_rest,
    "C7-mini-player-radial-cymatic": c7_mini,
}


if __name__ == "__main__":
    R.OUT = OUT
    QGuiApplication(sys.argv[:1])
    for name, fn in SHEETS.items():
        if len(sys.argv) < 2 or any(f in name for f in sys.argv[1:]):
            R.render(name, fn)
            print(name)

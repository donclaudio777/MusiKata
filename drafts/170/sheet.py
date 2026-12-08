"""Scratch: four ideas for the radial analyzer's inner ring (#170), no cover, no progress ring."""
import math, sys
sys.path.insert(0, "/home/dev/kata/MusiKata-mock170/docs/mockups/src")
import render as R
from render import *  # noqa

OUT = "/tmp/claude-1000/s/461012759924/scratchpad/inner/inner-options.png"
RAD = 80.0


def rays_and_curve(p, cx, cy, r0, reach, seed=12):
    vals = spectrum_values(48, seed); vals = vals + vals[::-1]
    n = len(vals)
    freq = [min(i, n - 1 - i) / (n / 2 - 1) for i in range(n)]
    ang = [-math.pi / 2 + (i + 0.5) / n * 2 * math.pi for i in range(n)]
    tips = [QPointF(cx + (r0 + 4 + v * reach) * math.cos(a), cy + (r0 + 4 + v * reach) * math.sin(a))
            for v, a in zip(vals, ang)]
    for i in range(n):
        c = theme_colour(freq[i]); c.setAlphaF(0.75)
        p.setPen(QPen(c, 2.2, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(cx + r0 * math.cos(ang[i]), cy + r0 * math.sin(ang[i])), tips[i])
    p.setBrush(Qt.NoBrush)
    for i, seg in enumerate(closed_curve(tips)):
        p.setPen(QPen(theme_colour((freq[i] + freq[(i + 1) % n]) / 2), 2.6, Qt.SolidLine, Qt.RoundCap))
        p.drawPath(seg)


def polar(p, cx, cy, fn, width=2.6, alpha=1.0, steps=360):
    """A closed curve r = fn(theta), theta from the top clockwise, coloured as the bands are (mirrored)."""
    pts = [(-math.pi / 2 + k / steps * 2 * math.pi) for k in range(steps + 1)]
    for k in range(steps):
        a0, a1 = pts[k], pts[k + 1]
        f = min(k, steps - k) / (steps / 2)
        c = theme_colour(f); c.setAlphaF(alpha)
        p.setPen(QPen(c, width, Qt.SolidLine, Qt.RoundCap))
        r0, r1 = fn(a0 + math.pi / 2), fn(a1 + math.pi / 2)
        p.drawLine(QPointF(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)),
                   QPointF(cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)))


def glow(p, cx, cy, r, a=0.22):
    g = QRadialGradient(cx, cy, r)
    g.setColorAt(0, col("accent", a)); g.setColorAt(0.7, col("cyan", a * 0.35)); g.setColorAt(1, col("cyan", 0.0))
    p.setPen(Qt.NoPen); p.setBrush(g); p.drawEllipse(QPointF(cx, cy), r, r)


def inner_breathe(p, cx, cy):
    glow(p, cx, cy, RAD * 1.05, 0.18)
    for k, (s, a) in enumerate(((0.80, 0.25), (0.88, 0.5), (0.96, 1.0))):   # now, and two fading echoes
        polar(p, cx, cy, lambda t, s=s: RAD * s, 3 if a == 1 else 1.5, a)


def inner_wave(p, cx, cy):
    glow(p, cx, cy, RAD * 1.05, 0.18)
    polar(p, cx, cy, lambda t: RAD * (0.86 + 0.07 * math.cos(6 * t)), 1.5, 0.45)
    polar(p, cx, cy, lambda t: RAD * (0.88 + 0.09 * math.cos(8 * t)), 3, 1.0)


def scope(t):
    t = abs(((t + math.pi) % (2 * math.pi)) - math.pi)   # mirrored left and right
    return (0.55 * math.sin(7 * t) + 0.3 * math.sin(19 * t + 1) + 0.15 * math.sin(41 * t + 2)) * math.sin(t) ** 0.3


def inner_scope(p, cx, cy):
    glow(p, cx, cy, RAD * 0.9, 0.12)
    polar(p, cx, cy, lambda t: RAD * (0.82 + 0.14 * scope(t)), 2.2, 1.0, 720)


def inner_ripples(p, cx, cy):
    for s, a in ((0.98, 0.15), (0.74, 0.4), (0.5, 0.75)):   # rings born on beats, growing and fading
        polar(p, cx, cy, lambda t, s=s: RAD * s, 2, a)
    glow(p, cx, cy, RAD * 0.42, 0.5)


IDEAS = (("A", "Breathing ring", "its size follows the loudness; echoes fade behind it", inner_breathe),
         ("B", "Smooth wave", "a ripple round the ring, its height from the loudness, turning slowly", inner_wave),
         ("C", "Oscilloscope", "the sound's own wave wrapped round the ring, mirrored", inner_scope),
         ("D", "Ripples", "a ring born at the centre on each beat, growing out and fading", inner_ripples))


def sheet(p):
    rect(p, 0, 0, W, H, 0, grad(0, 0, 0, H, [(0, "#0b0c12"), (1, "#141027")]))
    for i, (letter, name, what, fn) in enumerate(IDEAS):
        ox, oy = (i % 2) * W / 2, (i // 2) * H / 2
        if i % 2: line(p, ox, 0, ox, H, "border")
        if i // 2: line(p, 0, oy, W, oy, "border")
        cx, cy = ox + W / 4, oy + H / 4 + 14
        rays_and_curve(p, cx, cy, RAD + 14, 70)
        fn(p, cx, cy)
        text(p, ox + 20, oy + 14, f"{letter}  {name}", 15, "text", 700)
        text(p, ox + 20, oy + 36, what, 12, "muted", w=W / 2 - 40)


if __name__ == "__main__":
    R.OUT = __import__("pathlib").Path(OUT).parent
    QGuiApplication(sys.argv[:1])
    R.render("inner-options", sheet)

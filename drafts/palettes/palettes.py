# ruff: noqa
"""The palettes' colours, worked out and checked: each is three stops (the visualizations' gradient, its
middle the accent) and a progress colour, dark; the rest, and the light theme's, follow from them in OKLCH.
python palettes.py prints the table and fails where a contrast is under what R18.4 asks."""

import math

# name: start, accent (middle), end, progress; the first is the default; Neon is today's, by hand in Theme.qml
STOPS = {
    "Ember": ("#ffd84d", "#fb8a45", "#e23d4f", "#ffc53d"),
    "Neon": ("#22d3ee", "#a78bfa", "#f472b6", "#4ade80"),
    "Ocean": ("#3fe0d0", "#5aa9ff", "#7b7cf7", "#5eead4"),
    "Cobalt": ("#8fd0ff", "#3390ff", "#3a48f5", "#8fd0ff"),
    "Twilight": ("#2f8dff", "#7d6cff", "#dc7bff", "#6ea8ff"),
    "Amethyst": ("#ecd0ff", "#bb66ff", "#6d3cf0", "#dcb0ff"),
    "Aurora": ("#86efac", "#2cc8bb", "#a07cf5", "#a3f0b5"),
    "Forest": ("#e0e38a", "#55bd74", "#159a94", "#d3e07a"),
    "Volt": ("#ff2d42", "#4179ff", "#2f4dff", "#ff2d42"),
    "Brass": ("#fbeec4", "#d6ab55", "#b3683c", "#f3d58a"),
    "Sunset": ("#8b7bff", "#f272ae", "#ffb35c", "#ffb35c"),
    "Mono": ("#f8fafc", "#aab4c4", "#667287", "#e2e8f0"),
}
# a yellow dark enough for white paper turns olive, and a lilac grey, so the light theme's start from fuller ones
WARM = {
    "Ember": {"cyan": "#ffa61a", "progress": "#ffa61a"},
    "Brass": {"cyan": "#e0a94a"},
    "Amethyst": {"cyan": "#d08cff", "progress": "#c060ff"},
}
DARK = {"bg": "#0e1014", "side": "#12151b", "surface": "#171a21", "raised": "#1e222b"}
LIGHT = {"bg": "#f7f8fa", "side": "#eef0f4", "surface": "#ffffff", "raised": "#ffffff"}


def rgb(h):
    return [int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)]


def hexa(c):
    return "#" + "".join(f"{round(max(0, min(1, v)) * 255):02x}" for v in c)


def lin(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def gam(v):
    return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def lch(h):
    r, g, b = (lin(v) for v in rgb(h))
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    a = 1.9779984951 * l_ - 2.4285922050 * m + 0.4505937099 * s
    b2 = 0.0259040371 * l_ + 0.7827717662 * m - 0.8086757660 * s
    return (
        0.2104542553 * l_ + 0.7936177850 * m - 0.0040720468 * s,
        math.hypot(a, b2),
        math.atan2(b2, a),
    )


def from_lch(L, C, H):
    while True:  # less chroma until it fits sRGB
        a, b = C * math.cos(H), C * math.sin(H)
        l_, m, s = (
            (L + 0.3963377774 * a + 0.2158037573 * b) ** 3,
            (L - 0.1055613458 * a - 0.0638541728 * b) ** 3,
            (L - 0.0894841775 * a - 1.2914855480 * b) ** 3,
        )
        c = (
            4.0767416621 * l_ - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l_ + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l_ - 0.7034186147 * m + 1.7076147010 * s,
        )
        if all(-0.001 <= v <= 1.001 for v in c) or C < 0.002:
            return hexa([gam(max(0, v)) for v in c])
        C *= 0.97


def lum(h):
    return sum(k * lin(v) for k, v in zip((0.2126, 0.7152, 0.0722), rgb(h)))


def ratio(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def darker(h, grounds, least, top=1.0):
    """`h` as light as it can be at `least` on every one of `grounds`, its hue kept."""
    L, C, H = lch(h)
    L = min(L, top)
    while min(ratio(from_lch(L, C, H), g) for g in grounds) < least:
        L -= 0.004
    return from_lch(L, C, H)


def lighter(h, grounds, least, start):
    L, C, H = lch(h)
    L = max(L, start)
    while min(ratio(from_lch(L, C, H), g) for g in grounds) < least:
        L += 0.004
    return from_lch(L, C, H)


def palette(name):
    a, b, c, prog = STOPS[name]
    if name == "Neon":  # Theme.qml's own
        return (
            {
                "cyan": a,
                "accent": b,
                "pink": c,
                "progress": prog,
                "accentHi": "#c4b5fd",
                "accentSoft": "#2b2450",
                "sel": "#2a2550",
                "primaryA": "#6d28d9",
                "primaryB": "#7c3aed",
            },
            {
                "cyan": "#0e7490",
                "accent": "#6d4fd8",
                "pink": "#be185d",
                "progress": "#15803d",
                "accentHi": "#5b3cc4",
                "accentSoft": "#e9e3fd",
                "sel": "#e4ddfb",
                "primaryA": "#6d28d9",
                "primaryB": "#7c3aed",
            },
        )
    L, C, H = lch(b)
    soft = from_lch(0.30, min(C, 0.085) * (0.9 if C > 0.05 else 1), H)
    pb = darker(b, ["#ffffff"], 5.7)
    pl, pc, ph = lch(pb)
    d = {
        "cyan": a,
        "accent": b,
        "pink": c,
        "progress": prog,
        "accentHi": lighter(b, [soft, DARK["raised"]], 7.0, L + 0.085),
        "accentSoft": soft,
        "sel": soft,
        "primaryA": from_lch(pl - 0.05, pc, ph),
        "primaryB": pb,
    }
    grounds = list(LIGHT.values())
    lsoft = from_lch(0.93, min(C, 0.045), H)
    li = {
        "cyan": darker(a, grounds, 3.0),
        "accent": darker(b, grounds, 4.6),
        "pink": darker(c, grounds, 3.6),
        "progress": darker(prog, grounds, 3.6),
        "accentHi": darker(b, [*grounds, lsoft], 6.0),
        "accentSoft": lsoft,
        "sel": from_lch(0.915, min(C, 0.055), H),
        "primaryA": d["primaryA"],
        "primaryB": pb,
    }
    li |= {
        k: darker(v, grounds, 3.0 if k == "cyan" else 3.6) for k, v in WARM.get(name, {}).items()
    }
    if name == "Mono":  # greys need their steps spread the other way on white
        li |= {"cyan": "#858f9f", "pink": "#2f3947", "progress": "#626c7a"}
    return d, li


def icon_stops(name):
    """The app's icon in a palette: a stop too pale for its white bars deepened until they show as
    well as they do on today's cyan (1.8:1)."""
    out = []
    for h in STOPS[name][:3]:
        L, C, H = lch(h)
        C = C if name == "Mono" else max(C, 0.11)  # a pale cream or straw deepened goes grey
        c = h
        while ratio("#ffffff", c) < 1.8:
            L -= 0.004
            c = from_lch(L, C, H)
        out.append(c)
    return out


def checks(name):
    """(what, ratio, least) for each pair R18.4 asks about."""
    out = []
    for theme, pal, grounds, txt in (
        ("dark", palette(name)[0], DARK, "#eceef4"),
        ("light", palette(name)[1], LIGHT, "#14161c"),
    ):
        gs = list(grounds.values())
        out += [
            (f"{theme} link on surfaces", min(ratio(pal["accentHi"], g) for g in gs), 4.5),
            (
                f"{theme} link on selection",
                min(ratio(pal["accentHi"], pal[k]) for k in ("accentSoft", "sel")),
                4.5,
            ),
            (
                f"{theme} text on selection",
                min(ratio(txt, pal[k]) for k in ("accentSoft", "sel")),
                4.5,
            ),
            (f"{theme} accent on surfaces", min(ratio(pal["accent"], g) for g in gs), 3),
            (f"{theme} tick on accent", ratio(grounds["bg"], pal["accent"]), 3),
            (
                f"{theme} gradient ends on bg",
                min(ratio(pal[k], grounds["bg"]) for k in ("cyan", "pink")),
                3,
            ),
            (f"{theme} progress on bg", ratio(pal["progress"], grounds["bg"]), 3),
            (
                f"{theme} white on primary",
                min(ratio("#ffffff", pal[k]) for k in ("primaryA", "primaryB")),
                4.5,
            ),
        ]
    return out


# Machado et al. 2009, full severity, on linear RGB
CVD = {
    "protan": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "deutan": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "tritan": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
}


def lab(h):
    L, C, H = lch(h)
    return L, C * math.cos(H), C * math.sin(H)


def seen(h, m):
    c = [lin(v) for v in rgb(h)]
    return hexa([gam(max(0, min(1, sum(k * v for k, v in zip(row, c))))) for row in m])


def cvd(name):
    """The least distance (OKLab, x100) between neighbouring stops, as each kind of colour blindness sees them."""
    s = STOPS[name][:3]
    return {
        k: min(100 * math.dist(lab(seen(s[i], m)), lab(seen(s[i + 1], m))) for i in (0, 1))
        for k, m in CVD.items()
    }


# the Genres tiles' eight in each palette: its own colours, then others of its mood, far enough apart to
# tell as a tile draws them (a 30 % tint on the window's ground)
TILES = {
    "Neon": (
        "#a78bfa",
        "#22d3ee",
        "#fbbf24",
        "#f472b6",
        "#34d399",
        "#ff5a4f",
        "#4f83ff",
        "#b5e655",
    ),
    "Ocean": (
        "#3fe0d0",
        "#5aa9ff",
        "#7b7cf7",
        "#2fae6f",
        "#c9a3ff",
        "#ecd9a0",
        "#ff8f78",
        "#2d62d8",
    ),
    "Cobalt": (
        "#8fd0ff",
        "#3390ff",
        "#3a48f5",
        "#17b3b0",
        "#9a6bff",
        "#ecd8ae",
        "#6ff0b4",
        "#e07dff",
    ),
    "Twilight": (
        "#2f8dff",
        "#7d6cff",
        "#dc7bff",
        "#ff6f9f",
        "#2cc3cf",
        "#9a2ff0",
        "#ffb08c",
        "#c3ceff",
    ),
    "Amethyst": (
        "#ecd0ff",
        "#bb66ff",
        "#6d3cf0",
        "#f04fc0",
        "#ff9cb4",
        "#7f9bff",
        "#b02a68",
        "#d8b48c",
    ),
    "Aurora": (
        "#86efac",
        "#2cc8bb",
        "#a07cf5",
        "#4fb0ff",
        "#d6ee6a",
        "#f58ad0",
        "#2b9a4e",
        "#4a5cf0",
    ),
    "Forest": (
        "#e0e38a",
        "#55bd74",
        "#159a94",
        "#8d9a1f",
        "#b9743f",
        "#c94a70",
        "#93c9e0",
        "#f0a03c",
    ),
    "Volt": (
        "#ff2d42",
        "#4179ff",
        "#9a4dff",
        "#f546b4",
        "#2fd4ff",
        "#ff8a2e",
        "#b9c6e6",
        "#ffdb3d",
    ),
    "Brass": (
        "#fbeec4",
        "#d6ab55",
        "#b3683c",
        "#4fae98",
        "#b03a3a",
        "#8c9638",
        "#8a9fbe",
        "#e88fa8",
    ),
    "Ember": (
        "#ffd84d",
        "#fb8a45",
        "#e23d4f",
        "#d63aa6",
        "#8f4fd0",
        "#9ea32e",
        "#f6e0bd",
        "#5f86c9",
    ),
    "Sunset": (
        "#8b7bff",
        "#f272ae",
        "#ffb35c",
        "#ff6a5a",
        "#ffe694",
        "#a63fd0",
        "#5aa0ea",
        "#b02c5c",
    ),
    "Mono": (
        "#f8fafc",
        "#aab4c4",
        "#667287",
        "#cfa878",
        "#7fbf95",
        "#6b93d6",
        "#b787d0",
        "#cf7f7f",
    ),
}


def tiles(name, light=False):
    if not light:
        return list(TILES[name])
    # on white they keep their order from pale to deep, all deeper and the pale ones fuller; Mono's
    # white is its near black there, as its steps spread the other way
    out = []
    for h in TILES[name]:
        L, C, H = lch(h)
        if name == "Mono":
            out.append("#2f3947" if h == "#f8fafc" else from_lch(L * 0.80, C * 1.25, H))
        else:
            out.append(from_lch(L * 0.82, max(C, 0.10) * 1.1, H))
    return out


def tinted(c, bg, a=0.30):
    return hexa([y + (x - y) * a for x, y in zip(rgb(c), rgb(bg))])


def tile_checks(name):
    out = []
    for light, bg, muted in ((False, DARK["bg"], "#c9cdd8"), (True, LIGHT["bg"], "#2b2f3a")):
        t = [tinted(c, bg) for c in tiles(name, light)]
        d = min(
            (100 * math.dist(lab(a), lab(b)), i, j)
            for i, a in enumerate(t)
            for j, b in enumerate(t)
            if i < j
        )
        out.append((d, min(ratio(muted, c) for c in t)))
    return out


if __name__ == "__main__":
    bad = 0
    for n in STOPS:
        d, li = palette(n)
        print(n, "\n  dark ", d, "\n  light", li)
        print("  colour blind:", {k: round(v, 1) for k, v in cvd(n).items()})
        for what, r, least in checks(n):
            if r < least:
                bad += 1
                print(f"  UNDER {what}: {r:.2f} < {least}")
        for th, ((d, i, j), r) in zip(("dark", "light"), tile_checks(n)):
            print(
                f"  tiles {th}: nearest two {d:.1f} apart ({TILES[n][i]}, {TILES[n][j]}), small text {r:.1f}:1"
            )
        print("  least:", min((round(r / least, 2), what) for what, r, least in checks(n)))
    raise SystemExit(bad > 0)

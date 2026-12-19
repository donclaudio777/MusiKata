"""The five new palettes' colours, worked out as old.py's are, at the relaxed ratios."""
import math, sys
import palettes as O
STOPS = {
    "ruby": ("#ffa3ad", "#f22c4e", "#a80d3a", "#ffa3ad"),
    "tangerine": ("#ffc48a", "#ff7a14", "#c44300", "#ffc48a"),
    "citrine": ("#fff3a0", "#ffdd1f", "#dd9a00", "#fff3a0"),
    "emerald": ("#9df5bb", "#1fc46a", "#047a48", "#9df5bb"),
    "iris": ("#b9bdff", "#6459ff", "#4a1fd0", "#b9bdff"),
}
# the light theme's gradient starts from fuller ones where the dark's is pale
FULL = {"ruby": "#ff7d8e", "tangerine": "#ffa347", "citrine": "#ffc800", "emerald": "#3fdc85", "iris": "#9198ff"}
TILES = {
    "ruby": ("#ffa3ad", "#f22c4e", "#a80d3a", "#ff8a3d", "#d85ad0", "#f3dcc0", "#7a6ad8", "#5fb7a8"),
    "tangerine": ("#ffc48a", "#ff7a14", "#c44300", "#ffe14d", "#e0447a", "#4fb3a0", "#8a7fd6", "#93a832"),
    "citrine": ("#fff3a0", "#ffdd1f", "#dd9a00", "#a8c93a", "#f0743a", "#4fb7a6", "#d25c86", "#7f93dd"),
    "emerald": ("#9df5bb", "#1fc46a", "#047a48", "#c3e04a", "#2bc4d4", "#f0dfa0", "#5a86e0", "#e08a5a"),
    "iris": ("#b9bdff", "#6459ff", "#4a1fd0", "#3f9dff", "#c46bff", "#35c4c0", "#f07fb8", "#e8d4b0"),
}
HI = {"ruby": "#ffabb4", "citrine": "#ffe96b"}  # apart from the errors' red; still yellow
LINK = {"ruby": 6.6, "tangerine": 5.2}  # apart from the light theme's err and warn
DEEP = {"citrine": "#f7b900"}  # a yellow dark enough for white paper turns olive: gold instead
INK = {"citrine": "#2a2000"}
G = list(O.LIGHT.values())
def near(L, H): return L
def palette(n):
    a, b, c, prog = STOPS[n]
    L, C, H = O.lch(b)
    soft = O.from_lch(0.30, min(C, 0.085) * 0.9, H)
    if n in INK:
        pb, pa = b, O.from_lch(L - 0.06, C, H - 0.06)
    else:
        pb = O.darker(b, ["#ffffff"], 3.15)
        pl, pc, ph = O.lch(pb)
        pa = O.from_lch(pl - 0.05, pc, ph)
    d = dict(cyan=a, accent=b, pink=c, progress=prog,
             accentHi=HI.get(n) or O.lighter(b, [soft, O.DARK["raised"]], 5.5, L + 0.085),
             accentSoft=soft, sel=soft, primaryA=pa, primaryB=pb)
    lsoft = O.from_lch(0.93, min(C, 0.045), H)
    lsel = O.from_lch(0.915, min(C, 0.055), H)
    f = FULL[n]; b = DEEP.get(n, b)
    li = dict(cyan=O.darker(f, G, 2.05), accent=O.darker(b, G, 3.1), pink=O.darker(c, G, 3.1),
              progress=O.darker(f, G, 2.3), accentHi=O.darker(b, [*G, lsoft, lsel], LINK.get(n, 4.0)),
              accentSoft=lsoft, sel=lsel, primaryA=pa, primaryB=pb)
    return d, li
def icon(n):
    out = []
    for h in STOPS[n][:3]:
        L, C, H = O.lch(h); C = max(C, 0.11); c = h
        while O.ratio("#ffffff", c) < 1.8:
            L -= 0.004; c = O.from_lch(L, C, H)
        out.append(c)
    return out
def tiles(n, light):
    O.TILES[n] = TILES[n]
    return O.tiles(n, light)
if __name__ == "__main__":
    for n in STOPS:
        d, li = palette(n)
        ink = INK.get(n, "#ffffff")
        print("\n" + n, "hues", [round(math.degrees(O.lch(h)[2])) for h in STOPS[n][:3]])
        for th, p, gs, words in (("dark", d, O.DARK, ("#eceef4", "#c9cdd8", "#99a0b2")), ("light", li, O.LIGHT, ("#14161c", "#2b2f3a", "#545b6b"))):
            g = list(gs.values()); r = O.ratio
            print(" ", th, {k: v for k, v in p.items()})
            print("   link", round(min(r(p["accentHi"], x) for x in (*g, p["sel"], p["accentSoft"])), 2),
                  "words/sel", round(min(r(w, p[k]) for w in words for k in ("sel", "accentSoft")), 2),
                  "accent", round(min(r(p["accent"], x) for x in g), 2),
                  "ink", round(min(r(ink, p[k]) for k in ("primaryA", "primaryB")), 2),
                  "grad", [round(r(p[k], gs["bg"]), 2) for k in ("cyan", "pink", "progress")],
                  "knob", round(r("#eceef4" if th == "dark" else "#ffffff", p["accent"]), 2))
            t = [O.tinted(c, gs["bg"]) for c in tiles(n, th == "light")]
            m = min((math.dist(O.lab(a), O.lab(b)), i, j) for i, a in enumerate(t) for j, b in enumerate(t) if i < j)
            print("   tiles", round(m[0], 4), m[1:], "words", round(min(r(w, x) for w in words[:2] for x in t), 2))
            for s, v in dict(err=("#fb7185", "#be123c"), alarm=("#d92d2f",)*2, ok=("#34d399", "#047857"), warn=("#fbbf24", "#b45309")).items():
                q = min((round(math.dist(O.lab(p[k]), O.lab(v[th == "light"])), 3), k) for k in ("accent", "accentHi", "primaryB"))
                if q[0] < 0.08: print("   NEAR", s, q)
        print("  icon", icon(n), [round(O.ratio("#ffffff", c), 2) for c in icon(n)])

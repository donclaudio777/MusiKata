"""Draws the decision aid for one question of the first pairing of different libraries (#180): where
and how the person agrees that two libraries become one. The situation on both computers, then each
option's screens on both: the question, then what each shows after.

    python docs/mockups/src/first_pairing_aids.py

These are aids for the owner's decision, not the app's mockups: render.py's own screens are
untouched, and the frames go to docs/mockups/first-pairing/, named `Q11-<n>-<what>.png`, with
contact sheets of four frames each in docs/mockups/first-pairing/sheets/. Each frame has a caption
strip (the frame's id, the option and one line on what it shows), then a panel per computer, titled
with its name in its colour: a part of that computer's screen as render.py draws it (the pairing
panel as S09 draws it, its endings as S10, the request as X09), and a note under it.

The story: Laptop's ~/Music holds 1,020 songs, a library of its own; Desktop's holds 1,412, in a
cluster with Studio-PC. Laptop presses Find computers and picks Desktop. Desktop's library id is
kept, as it is the one already in a cluster.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import render as R  # noqa: E402
from render import CCOL, W, button, col, icon, line, para, pointer, rect, shadow, tooltip, tw  # noqa: E402

PROBLEMS = []   # what a frame cut short or drew past its room: (where, what), reported after drawing


def _text(p, x, y, s, size=13, color="text", weight=400, w=2000, h=None, align="left", mono=False, middle=False):
    """render.text, noting any text it has to cut short to fit."""
    if R.tw(s, size, weight, mono) > w + 0.5:
        PROBLEMS.append(("cut", s))
    return _render_text(p, x, y, s, size, color, weight, w, h, align, mono, middle)


_render_text = R.text
R.text = text = _text


# ------------------------------------------------------------------ the question's own box
_render_status_box = R.status_box


def _status_box(p, x, y, w, st):
    """render.status_box, and a tone of its own for a question to agree to ("ask"): the merge glyph
    in the accent, on the accent's soft fill."""
    if st[0] != "ask":
        return _render_status_box(p, x, y, w, st)
    _, title, sub = st
    h = R.status_h(w, st)
    rect(p, x, y, w, h, 10, "accentSoft", col("accent", 0.45))
    icon(p, "merge", x + 22, y + 23, 15, "accentHi", 1.8)
    text(p, x + 42, y + 12, title, 13.5, "text", 600, h=22, w=w - 56)
    if sub:
        para(p, x + 42, y + 36, w - 64, sub, 12.5, "#c9cdd8")
    return h


R.status_box = _status_box   # pair_panel finds it by name in render

IP = {"Desktop": "192.168.1.37", "Laptop": "192.168.1.41"}
WORDS = R.WORDS   # "maple · drift · onion", as S09 draws it
CAP_H = 88
PX, PW, GAP = 20, 600, 40          # two panels side by side: the first's left, each one's width, between
TOP = 100                          # a panel's heading
FOOT = 792                         # the frame's foot, less its margin
QUESTIONS = {"Q11": "Agreeing to make two libraries one"}
FRAMES = []

ASK_SUB = "Songs on one side go to the other; songs that differ are listed to settle."
ASK_L = ("ask", "Desktop's library and this one will become one", f"1,020 songs here, 1,412 there. {ASK_SUB}")
ASK_D = ("ask", "Laptop's library and this one will become one", f"1,412 songs here, 1,020 there. {ASK_SUB}")
COMBINE_TIP = "Make one library of the two, on every computer"
PAIRED_L = ("ok", "Paired with Desktop", "Comparing 1,020 songs here with 1,412 there. Songs that differ are "
            "listed in Needs attention.")
PAIRED_D = ("ok", "Paired with Laptop", "Comparing 1,412 songs here with 1,020 there. Songs that differ are "
            "listed in Needs attention.")
TODAY = ("warn", "This folder holds another library.", "Pairing it with Desktop's comes in a later version.")
DONE_TITLE = "Pair with Laptop"   # the request's title once the pairing came to something, as the panel's
ASKING = (("Cancel", "ghost"), ("Combine", "primary"))          # the panel's: its default last, as Pair is
ASKING_REQ = (("Combine", "ghost"), ("Cancel", "primary"))      # the request's: Cancel the default, as X09's


# ------------------------------------------------------------------ measuring
def measure(fn):
    """What `fn(p)` returns, drawn where no one sees it, its problems forgotten."""
    img = R.QImage(8, 8, R.QImage.Format_RGB32)
    p = R.QPainter(img)
    n = len(PROBLEMS)
    try:
        return fn(p)
    finally:
        p.end()
        del PROBLEMS[n:]


def zoomed(p, x, y, region, draw, k):
    """`region` of what `draw(p)` paints on a window of its own, drawn k times as large with its top
    left at (x, y): painted apart first, so nothing it draws reaches past it."""
    img = R.QImage(W * R.SCALE, R.H * R.SCALE, R.QImage.Format_RGB32)
    img.fill(R.QColor(R.C["bg"]))
    q = R.QPainter(img)
    q.setRenderHints(R.QPainter.Antialiasing | R.QPainter.TextAntialiasing | R.QPainter.SmoothPixmapTransform)
    q.scale(R.SCALE, R.SCALE)
    draw(q)
    q.end()
    rx, ry, rw, rh = region
    p.save()
    p.setRenderHint(R.QPainter.SmoothPixmapTransform)
    s = R.SCALE
    p.drawImage(R.QRectF(x, y, rw * k, rh * k), img, R.QRectF(rx * s, ry * s, rw * s, rh * s))
    p.restore()
    rect(p, x, y, rw * k, rh * k, 0, None, col("#ffffff", 0.12))


# ------------------------------------------------------------------ where a dialog sits on its screen
MARGIN = 20   # the screen shown around a dialog
MASKS = {}


def _quiet_text(p, x, y, s, size=13, color="text", weight=400, w=2000, h=None, align="left", mono=False,
                middle=False):
    """render.text's width, nothing drawn."""
    fm = R.QFontMetricsF(R.font(size, weight, mono))
    return fm.horizontalAdvance(fm.elidedText(s, R.Qt.ElideMiddle if middle else R.Qt.ElideRight, w))


def text_mask(key, backdrop):
    """Where `backdrop(p)` draws words or glyphs: the screen drawn with them and without, compared."""
    if key in MASKS:
        return MASKS[key]
    import numpy as np

    def shot(quiet):
        img = R.QImage(W, R.H, R.QImage.Format_RGB32)
        img.fill(R.QColor(R.C["bg"]))
        q = R.QPainter(img)
        q.setRenderHints(R.QPainter.Antialiasing | R.QPainter.TextAntialiasing)
        saved = R.text, R.para, R.icon
        if quiet:   # words and glyphs left out
            R.text, R.icon = _quiet_text, lambda *a, **k: None
            R.para = lambda p, x, y, w, s, size=12, color="muted", weight=400: R.para_h(w, s, size, weight)
        try:
            backdrop(q)
        finally:
            R.text, R.para, R.icon = saved
            q.end()
        ptr = img.constBits()
        return np.frombuffer(ptr, np.uint8, img.sizeInBytes()).reshape(R.H, img.bytesPerLine())[:, :W * 4].astype(
            np.int16).reshape(R.H, W, 4)[:, :, :3].copy()

    words = (np.abs(shot(False) - shot(True)).max(axis=2) > 6).astype(np.int64)
    MASKS[key] = np.pad(words.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return MASKS[key]


def place(key, backdrop, w, h, below=0, near=(380, 150)):
    """Where a dialog `w` by `h` sits on the screen `backdrop` draws so that the screen shown around
    it (MARGIN, and `below` more under it) cuts no words or glyphs in two: the place nearest `near`."""
    s = text_mask(key, backdrop)

    def words(x0, y0, x1, y1):
        return s[y1, x1] - s[y0, x1] - s[y1, x0] + s[y0, x0]

    best = None
    for y in range(MARGIN + 2, int(R.H - h - MARGIN - below - 2), 2):
        for x in range(MARGIN + 2, int(W - w - MARGIN - 2), 2):
            d = (x - near[0]) ** 2 + (y - near[1]) ** 2
            if best and d >= best[0]:
                continue
            x0, y0, x1, y1 = x - MARGIN, y - MARGIN, x + w + MARGIN, int(y + h + MARGIN + below)
            if words(x0, y0, x1, y1) - words(x, y, x + w, int(y + h)) == 0:
                best = (d, x, y)
    if best is None:
        PROBLEMS.append(("no clean place", key))
        return near
    return best[1], best[2]


# ------------------------------------------------------------------ Laptop: the pairing panel (S09, S10)
def laptop_backdrop(p):
    R.sync_page(p, found=R.LAPTOP_FOUND, **R.LAPTOP_PAGE)
    rect(p, 0, 0, W, R.H, 0, col("scrim", 0.55))


def laptop(words=None, status=None, buttons=(("Cancel", "ghost"), ("Pair", "primary")), press=None, paired=False,
           tip=None):
    """Laptop's screen: Settings › Sync as S09 draws it, the pairing panel over it; `tip`, a tooltip
    under the button pressed. Returns (draw, region)."""
    h = R.pair_panel_h(words=words, status=status)
    extra = 30 if tip else 0
    lx, ly = place("laptop", laptop_backdrop, R.PANEL_DW, h, extra)

    def draw(p):
        laptop_backdrop(p)
        _, at = R.pair_panel(p, lx, ly, who="Desktop", addr=IP["Desktop"], words=words, status=status,
                             buttons=buttons, press=press, paired=paired)
        if tip:
            bx, by = at[press]
            tooltip(p, bx + 50 - tw(tip, 12) - 24, by + 28, tip)
    return draw, (lx - MARGIN, ly - MARGIN, R.PANEL_DW + 2 * MARGIN, h + 2 * MARGIN + extra)


# ------------------------------------------------------------------ Desktop: the request (X09)
REQ_SUB = "It gets your whole library and can change it on every computer."


def request_h(words=None, status=None, sub=REQ_SUB):
    if words and not status:
        return measure(lambda q: R.pair_dialog(q, 0, 0, who="Laptop", addr=IP["Laptop"], words=words))
    w = R.PAIR_W
    sub_h = R.para_h(w - 56, sub, 13.5) + 12 if sub else 0
    return 56 + sub_h + R.status_h(w - 56, status) + 16 + 74


def request_dialog(p, x, y, words=None, status=None, buttons=ASKING_REQ, press=None, sub=REQ_SUB, title=None):
    """The request as X09 draws it: with `words` alone, render.py's own; with `status`, the same
    dialog, its title and sub as X09's, then what the pairing came to in the panel's box (S09), in the
    words' place, and `buttons`, the last the default. Returns where its buttons are."""
    w = R.PAIR_W
    if words and not status:   # X09's own: Pair, then Cancel, the default
        h = R.pair_dialog(p, x, y, who="Laptop", addr=IP["Laptop"], words=words)
        fy = y + h - 74
        at = {"Cancel": (x + w - 28 - 55, fy + 37), "Pair": (x + w - 28 - 110 - 12 - 50, fy + 37)}
    else:
        h = request_h(words, status, sub)
        shadow(p, x, y, w, h, 16, 28)
        rect(p, x, y, w, h, 16, "surface", "borderStrong")
        text(p, x + 28, y + 22, title or f"Pair with 'Laptop' at {IP['Laptop']}?", 18, "text", 700, w=w - 56)
        yy = y + 56
        if sub:
            yy += para(p, x + 28, yy, w - 56, sub, 13.5, "#c9cdd8") + 12
        R.status_box(p, x + 28, yy, w - 56, status)
        fy = y + h - 74
        line(p, x, fy, x + w, fy, "border")
        at = {}
        bx = x + w - 28
        for label, kind in reversed(buttons):
            bw = max(100, tw(label, 13, 600) + 40)
            bx -= bw
            button(p, bx, fy + 17, label, kind, w=bw, h=40)
            at[label] = (bx + bw / 2, fy + 37)
            bx -= 12
    if press:
        pointer(p, at[press][0] + 4, at[press][1] + 4)
    return at


def desktop_backdrop(p):
    R.l01_albums(p, sync="synced")
    rect(p, 0, 0, W, R.H, 0, col("scrim", 0.62))


def desktop(words=None, status=None, buttons=ASKING_REQ, press=None, sub=REQ_SUB, title=None):
    """Desktop's screen: its library (L01, paired with Studio-PC) under the request; `title`, the
    request's own once the pairing came to something. Returns (draw, region)."""
    h = request_h(words, status, sub)
    dx, dy = place("desktop", desktop_backdrop, R.PAIR_W, h, near=(370, 150))

    def draw(p):
        desktop_backdrop(p)
        request_dialog(p, dx, dy, words, status, buttons, press, sub, title)
    return draw, (dx - MARGIN, dy - MARGIN, R.PAIR_W + 2 * MARGIN, h + 2 * MARGIN)


# ------------------------------------------------------------------ the frame
def caption(p, fid, step, name, say):
    """The frame's id the owner quotes ("Q11-2"), the option, the question; one line on what it shows."""
    rect(p, 0, 0, W, CAP_H, 0, "side")
    line(p, 0, CAP_H - 0.5, W, CAP_H - 0.5, "borderStrong")
    iw = tw(fid, 17, 800) + 22
    rect(p, 20, 9, iw, 28, 8, "accentSoft", "accent")
    text(p, 20, 9, fid, 17, "text", 800, w=iw, h=28, align="center")
    x = 20 + iw + 14
    x += text(p, x, 10, step, 15, "accentHi", 700, h=26) + 14
    text(p, x, 10, name, 15, "text", 600, h=26, w=W - 20 - x)
    if tw(say, 13) > W - 40:
        PROBLEMS.append(("caption wraps", say))
    para(p, 20, 50, W - 40, say, 13, "#c9cdd8")


def P(comp, what, view, note="", inset=None):
    """A panel: `comp`'s screen, `view` its (draw, region), under its heading (the computer's name in
    its colour, and what the panel shows), and a note under it; `inset`, a smaller part of the same
    computer's screen beside the note: (view, k, its label)."""
    draw, region = view
    return {"comp": comp, "what": what, "draw": draw, "region": region, "note": note, "inset": inset}


def draw_panel(p, pn, x, w=PW):
    y = TOP
    icon(p, "computer", x + 9, y + 10, 16, CCOL[pn["comp"]], 1.6)
    nw = text(p, x + 24, y, pn["comp"], 14, "text", 700, h=20)
    text(p, x + 24 + nw + 10, y + 1, pn["what"], 12.5, "muted", h=20, w=w - 34 - nw)
    rx, ry, rw, rh = pn["region"]
    k = min(w / rw, 1.1)
    zx = x + (w - rw * k) / 2
    zy = y + 26
    zoomed(p, zx, zy, (rx, ry, rw, rh), pn["draw"], k)
    ny = zy + rh * k + 14
    nx, nwid = x, w
    if pn["inset"]:
        (idraw, iregion), ik, ilabel = pn["inset"]
        text(p, x, ny, ilabel.upper(), 10, "faint", 700, h=16, w=iregion[2] * ik)
        zoomed(p, x, ny + 18, iregion, idraw, ik)
        if ny + 18 + iregion[3] * ik > FOOT + 2:
            PROBLEMS.append(("inset past the foot", pn["comp"]))
        nx, nwid = x + iregion[2] * ik + 18, w - iregion[2] * ik - 18
    if pn["note"]:
        nh = para(p, nx, ny, nwid, pn["note"], 12.5, "#c9cdd8")
        if ny + nh > FOOT + 4:
            PROBLEMS.append(("note past the foot", pn["note"][:40]))


def frame(n, slug, step, say, *panels):
    FRAMES.append({"q": "Q11", "n": n, "slug": slug, "step": step, "say": say, "panels": panels})


def draw_frame(p, fr):
    rect(p, 0, 0, W, R.H, 0, "bg")
    caption(p, f"{fr['q']}-{fr['n']}", fr["step"], QUESTIONS[fr["q"]], fr["say"])
    for i, pn in enumerate(fr["panels"]):
        draw_panel(p, pn, PX + i * (PW + GAP))


# ------------------------------------------------------------------ the frames
def build():
    frame(1, "before", "Before",
          "Both pressed Pair on the same words. Today the pairing then ends (S10); with #180 it goes on, the two "
          "libraries compared song by song.",
          P("Laptop", "1,020 songs, its own library", laptop(words=WORDS, press="Pair"),
            "With #180, Desktop's library id is kept (it is already in a cluster), so Laptop's library is the one "
            "that changes most.",
            inset=(laptop(status=TODAY, buttons=(("Close", "primary"),)), 0.5, "Today, after the words (S10)")),
          P("Desktop", "1,412 songs, paired with Studio-PC", desktop(words=WORDS, press="Pair"),
            "Before the words are confirmed, each side knows only the other's display name (R20.10). Who agrees, "
            "and when, to the two becoming one?"))

    frame(2, "a-asked", "Option A",
          "After the words, both screens ask; the pairing goes on only once both press Combine.",
          P("Laptop", "the panel asks", laptop(status=ASK_L, buttons=ASKING, press="Combine", tip=COMBINE_TIP),
            "Combine is the panel's default, as Pair is. Pressed here first, the panel waits for Desktop, as it "
            "waits for Pair.",
            inset=(laptop(status=("wait", "Waiting for Desktop to press Combine", ""), buttons=(("Cancel", "ghost"),)),
                   0.5, "Combine pressed here")),
          P("Desktop", "the request asks", desktop(status=ASK_D, press="Combine"),
            "The same question, its counts turned round. Cancel stays the request's default, as on X09. Nothing "
            "is written on either computer until both press Combine."))

    frame(3, "a-combined", "Option A, both pressed Combine",
          "Paired: the libraries are compared at once, on both, and Desktop's library id is kept.",
          P("Laptop", "paired, comparing", laptop(status=PAIRED_L, buttons=(("Done", "primary"),), paired=True),
            "What agrees and the songs on one side only sync at once; each song that differs is listed in Needs "
            "attention's Sync group, on every copy."),
          P("Desktop", "its request, paired", desktop(status=PAIRED_D, buttons=(("Done", "primary"),), sub=None,
                                                          title=DONE_TITLE),
            "The request says it is paired rather than just closing, as this library changes too. Studio-PC hears "
            "of Laptop as of any new copy."))

    frame(4, "a-cancel", "Option A, one side cancels",
          "Desktop presses Cancel at the question: the pairing ends on both, as a pairing ends today; nothing "
          "changed.",
          P("Laptop", "the panel ends", laptop(status=("warn", "Desktop cancelled", "Nothing changed."),
                                                buttons=(("Close", "primary"),)),
            "As S10's \"Desktop cancelled\". Laptop keeps its own library, unpaired; Find computers can try again."),
          P("Desktop", "Cancel pressed", desktop(status=ASK_D, press="Cancel"),
            "The request closes. Had Laptop pressed Cancel instead, the request says so.",
            inset=(desktop(status=("warn", "Laptop cancelled", "Nothing changed."), buttons=(("Close", "primary"),),
                           sub=None, title=DONE_TITLE), 0.5, "Laptop pressed Cancel")))

    frame(5, "b-asked", "Option B",
          "Only the computer that asked (Laptop pressed Pair first) is asked; Desktop's request shows the words "
          "and Pair, as today.",
          P("Laptop", "the panel asks", laptop(status=ASK_L, buttons=ASKING, press="Combine", tip=COMBINE_TIP),
            "The same question as A's, on Laptop alone. Cancel here ends the pairing on both, \"Laptop cancelled\" "
            "on Desktop."),
          P("Desktop", "the request, as today", desktop(words=WORDS, press="Pair"),
            "Desktop's Pair is its whole say: \"It gets your whole library and can change it on every computer\" "
            "is all it is told before its library takes in Laptop's songs."))

    frame(6, "b-combined", "Option B, Laptop pressed Combine",
          "Paired at once on both: Desktop first hears that the libraries become one once they already have.",
          P("Laptop", "paired, comparing", laptop(status=PAIRED_L, buttons=(("Done", "primary"),), paired=True),
            "The same as A's once both pressed Combine."),
          P("Desktop", "its request, paired", desktop(status=PAIRED_D, buttons=(("Done", "primary"),), sub=None,
                                                          title=DONE_TITLE),
            "Desktop's person learns of the 1,020 songs, and of any listed to settle, only here and in Needs "
            "attention."))

    frame(7, "c-before-words", "Option C",
          "Asked before the words, as soon as the other's library is known; the words follow once both press "
          "Combine. R20.10 would have to tell more first.",
          P("Laptop", "Desktop picked: the panel asks", laptop(status=ASK_L, buttons=ASKING, press="Combine"),
            "Laptop learns that Desktop's folder holds a library and its song count before the words prove it is "
            "Desktop. After Combine on both: the words, then Pair, then as A-3."),
          P("Desktop", "the request asks first", desktop(status=ASK_D, press="Combine"),
            "Told to any computer that asks to pair, before the words: this folder holds a library, of 1,412 songs. "
            "R20.10 tells only the display name until the words are confirmed."))


# ------------------------------------------------------------------ the sheets
def sheets(out):
    """Contact sheets, four frames to a sheet."""
    from PIL import Image
    (out / "sheets").mkdir(exist_ok=True)
    for old in (out / "sheets").glob("*.png"):
        old.unlink()
    made = []
    for q in QUESTIONS:
        files = sorted(out.glob(f"{q}-*.png"), key=lambda f: int(re.match(rf"{q}-(\d+)-", f.name).group(1)))
        for i in range(0, len(files), 4):
            sheet = Image.new("RGB", (2564, 1604), (58, 63, 75))
            for j, f in enumerate(files[i:i + 4]):
                im = Image.open(f).convert("RGB").resize((1280, 800), Image.LANCZOS)
                sheet.paste(im, ((j % 2) * 1284, (j // 2) * 804))
            name = f"{q}-sheet{i // 4 + 1}.png"
            # 256 colours as render.py keeps them: the design tokens and the computers' colours exactly
            tokens = sorted({R.QColor(v).getRgb()[:3] for v in [*R.C.values(), *CCOL.values(), "#c9cdd8", "#ffffff"]})
            chosen = sheet.quantize(256 - len(tokens)).getpalette()[:3 * (256 - len(tokens))]
            palette = Image.new("P", (1, 1))
            palette.putpalette(chosen + [v for t in tokens for v in t])
            sheet.quantize(palette=palette, dither=Image.Dither.NONE).save(out / "sheets" / name, optimize=True)
            made.append((name, [f.name for f in files[i:i + 4]]))
    return made


def main():
    R.QGuiApplication(sys.argv[:1])
    out = R.OUT / "first-pairing"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    build()
    for fr in FRAMES:
        name = f"first-pairing/{fr['q']}-{fr['n']}-{fr['slug']}"
        del PROBLEMS[:]
        R.render(name, lambda p, fr=fr: draw_frame(p, fr))
        print(name, *(f"\n    {k}: {w}" for k, w in sorted(set(PROBLEMS))))
    for name, files in sheets(out):
        print("sheets/" + name, *files)


if __name__ == "__main__":
    main()

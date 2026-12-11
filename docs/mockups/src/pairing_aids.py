"""Draws the decision aids for sync pairing's open questions (#177): for each question, the situation
on the computers concerned, then a frame per option showing its outcome on each computer it affects.

    python docs/mockups/src/pairing_aids.py [question-filter ...]

These are aids for the owner's decisions, not the app's mockups: render.py's own screens are
untouched, and the frames go to docs/mockups/pairing/, named `<Q>-<n>-<what>.png`, with contact
sheets of four frames each in docs/mockups/pairing/sheets/. Each frame has a caption strip (the
frame's id, the option and one line on what it shows), then one panel per computer, titled with its
name in its colour: a part of that computer's screen as render.py draws it (Settings › Sync as S06
draws it, the pairing request as X09, the music folder's card as L39), and a note under it.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import render as R  # noqa: E402
from render import CCOL, W, button, chip, col, icon, line, para, pointer, rect, shadow, toggle, tooltip, tw  # noqa: E402

PROBLEMS = []   # what a frame cut short or drew past its room: (where, what), reported after drawing


def _text(p, x, y, s, size=13, color="text", weight=400, w=2000, h=None, align="left", mono=False, middle=False):
    """render.text, noting any text it has to cut short to fit."""
    if R.tw(s, size, weight, mono) > w + 0.5:
        PROBLEMS.append(("cut", s))
    return _render_text(p, x, y, s, size, color, weight, w, h, align, mono, middle)


_render_text = R.text
R.text = text = _text

IP = {"Desktop": "192.168.1.37", "Laptop": "192.168.1.41", "Studio-PC": "192.168.1.20", "Media-PC": "192.168.1.45"}
CAP_H = 88
PX, PW, GAP = 20, 600, 40          # two panels side by side: the first's left, each one's width, between
TOP = 100                          # a panel's heading
FOOT = 792                         # the frame's foot, less its margin
QUESTIONS = {
    "Q4": "How a removed computer hears of its removal",
    "Q7": "Can a computer unpair itself",
    "Q9": "Not enough room to pair",
    "Q11": "A folder holding another library",
    "Q13": "A pairing request with no window open",
    "Q14": "An unpaired copy at an added address",
    "Q15": "Pair again on a refused line",
}
FRAMES = []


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


def para_h(w, s, size=12, weight=400):
    f = R.font(size, weight)
    return R.QFontMetricsF(f).boundingRect(R.QRectF(0, 0, w, 2000), R.Qt.TextWordWrap, s).height()


def zoomed(p, x, y, region, draw, k):
    """`region` of what `draw(p)` paints on a window of its own, drawn k times as large with its top
    left at (x, y): painted apart first, so nothing it draws (a cover's own clip) reaches past it."""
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


# ------------------------------------------------------------------ the copies' lines
def on(name, rest=" · Online"):
    return {"tone": "ok", "name": name, "rest": [(rest, "muted")]}


def seen(name, when):
    return {"tone": "faint", "name": name, "rest": [(f" · Last seen {when}", "muted")]}


def warn(name, words, pre=" · ", hint="", buttons=("Unpair",)):
    return {"tone": "warn", "name": name, "rest": [(pre, "muted"), (words, "warn")], "hint": hint,
            "buttons": buttons}


def refused_by(name):
    return warn(name, f"{name} refused this computer", hint=f"Look at {name}'s Sync page to see why")


def copy_line(p, cx, ly, cw, c, at):
    """One copy's line (R20.12), as render.copy_line draws it, noting where its buttons are; a line
    for an address with no copy paired at it has an empty swatch."""
    hint = c.get("hint", "")
    lh = 36
    if hint:
        text(p, cx + 56, ly + 30, hint, 11.5, "muted", h=16, w=cw - 200)
    if c["tone"] == "warn":
        icon(p, "attention", cx + 20, ly + lh / 2, 14, "warn", 1.7)
    else:
        rect(p, cx + 16, ly + lh / 2 - 4, 8, 8, 4, c["tone"])
    if c["name"] in CCOL:
        rect(p, cx + 34, ly + lh / 2 - 7, 14, 14, 4, CCOL[c["name"]], col("#ffffff", 0.25))
    else:
        rect(p, cx + 34, ly + lh / 2 - 7, 14, 14, 4, None, "borderStrong", dash=[2, 2])
    nw = text(p, cx + 56, ly, c["name"], 13, "text", 600, h=lh)
    bx = cx + cw - 10
    for b in reversed(c.get("buttons", ("Unpair",))):
        bw = tw(b, 12, 600) + 32
        bx -= bw
        button(p, bx, ly + (lh - 26) / 2, b, "ghost", h=26, w=bw, size=12)
        at["btn"][(c["name"], b)] = (bx + bw / 2, ly + lh / 2)
        bx -= 8
    R.runs(p, cx + 56 + nw, ly, c["rest"], 12.5, h=lh, w=bx - (cx + 56 + nw) - 8)


def notice_box(p, x, y, w, tone, title, sub):
    """A line in the place of the copies' list, with its glyph: what became of this computer's sync."""
    h = 30 + para_h(w - 64, sub, 12) + 12
    rect(p, x, y, w, h, 10, "warnSoft" if tone == "warn" else "surface", col("warn", 0.4) if tone == "warn" else "border")
    icon(p, "attention" if tone == "warn" else "sync", x + 22, y + 21, 15, "warn" if tone == "warn" else "muted", 1.7)
    text(p, x + 42, y + 10, title, 13.5, "text", 600, h=22, w=w - 56)
    para(p, x + 42, y + 33, w - 64, sub, 12, "#c9cdd8")
    return h


# ------------------------------------------------------------------ Settings › Sync
PAGE_W, PAGE_H = 900, 764
PAGE_X, PAGE_Y = (W - PAGE_W) / 2, (R.H - PAGE_H) / 2
CX, CW = PAGE_X + 236, PAGE_W - 236 - 28   # the page's content
PAGE_REGION_X, PAGE_REGION_W = CX - 20, CW + 40


def page(p, me, copies=(), refusals=(), notice=None, own=None, port="22718", card="synced", empty=None,
         pointer_at=None, tip=None):
    """Settings › Sync on `me`, as render.sync_page draws it (S06), its rows in R20.6's order, to the
    speed limit: `copies`' lines (or `notice` in their place, or `empty`'s words in an empty list),
    the refused keys (`refusals`: words, tries, buttons, the Explain chip's words or None), and `own`,
    a row of this computer's own after Name and port (Q7). Returns where things are: "btn" (a line's
    or a row's buttons), "end" (the page's foot)."""
    R.l01_albums(p, sync=card)
    x, y = R.dialog(p, PAGE_W, PAGE_H, "Settings")
    R.settings_nav(p, x, y, PAGE_H, "Sync")
    cx, cw = CX, CW
    at = {"btn": {}}
    tx = text(p, cx, y + 70, "Sync", 17, "text", 700)
    chip(p, cx + tx + 12, y + 73, "Shared", "muted", "raised", 22)

    def row(yy, head, sub, ctl, ctl_w):
        text(p, cx, yy, head, 13.5, "text", 600, w=cw - ctl_w - 24)
        R.runs(p, cx, yy + 21, sub if isinstance(sub, list) else [(sub, "muted")], 12, w=cw - ctl_w - 24)
        ctl(yy)
        line(p, cx, yy + 46, cx + cw, yy + 46, "border")
        return 52

    def box(xr, v, bw, words, mono=False):
        rect(p, xr - bw, v + 6, bw, 32, 8, "input", "border")
        text(p, xr - bw + 12, v + 6, words, 13, "text", h=32, w=bw - 24, mono=mono)

    yy = y + 108
    yy += row(yy, "Sync", "Keep this library in step on your other computers.",
              lambda v: toggle(p, cx + cw - 36, v + 12, True), 36)

    def name_port(v):
        box(cx + cw, v, 82, port, mono=True)
        text(p, cx + cw - 82 - 44, v + 6, "Port", 12, "muted", h=32, w=36, align="right")
        box(cx + cw - 82 - 52, v, 150, me)
        rect(p, cx + cw - 82 - 52 - 150 - 22, v + 15, 14, 14, 4, CCOL[me], col("#ffffff", 0.25))
    yy += row(yy, "Name and port", [("This computer: ", "muted"), (f"{IP[me]}:{port}", "text")], name_port, 330)
    if own:
        head, sub, label = own
        bw = tw(label, 12.5, 600) + 32

        def own_button(v):
            button(p, cx + cw - bw, v + 6, label, "ghost", h=32, w=bw, size=12.5)
            at["btn"][("own", label)] = (cx + cw - bw / 2, v + 22)
        yy += row(yy, head, sub, own_button, bw)
    bw = button(p, cx, yy + 2, "Find computers", "primary", "search", h=34, size=12.5)
    button(p, cx + bw + 10, yy + 2, "Add by address…", "ghost", "plus", h=34, size=12.5)
    at["btn"][("page", "Add by address…")] = (cx + bw + 10 + 80, yy + 19)
    yy += 50
    text(p, cx, yy, "COPIES", 10.5, "faint", 700, h=18)
    yy += 22
    if notice:
        yy += notice_box(p, cx, yy, cw, *notice) + 6
    elif not copies:
        rect(p, cx, yy, cw, 40, 10, None, "border", dash=[3, 3])
        text(p, cx + 16, yy, empty or "No other copies", 12.5, "muted", h=40, w=cw - 32)
        yy += 46
    else:
        heights = [52 if c.get("hint") else 36 for c in copies]
        rect(p, cx, yy, cw, sum(heights), 10, "surface", "border")
        ly = yy
        for i, (c, lh) in enumerate(zip(copies, heights)):
            if i:
                line(p, cx + 12, ly, cx + cw - 12, ly, "border")
            copy_line(p, cx, ly, cw, c, at)
            ly += lh
        yy = ly + 6
    text(p, cx, yy, "Unpairing doesn't take the music off that computer.", 12, "faint", h=20, w=cw)
    yy += 30
    if refusals:
        text(p, cx, yy - 4, "REFUSED", 10.5, "faint", 700, h=18)
        yy += 18
        rh = 48
        rect(p, cx, yy, cw, rh * len(refusals), 10, "surface", "border")
        for i, (words, tries, buttons, explaining) in enumerate(refusals):
            ry = yy + i * rh
            if i:
                line(p, cx + 12, ry, cx + cw - 12, ry, "border")
            text(p, cx + 16, ry + 5, words, 12.5, "text", h=20, w=cw - 32)
            text(p, cx + 16, ry + 25, tries, 11.5, "muted", h=18, w=200)
            bx = cx + cw - 10
            for b in reversed(buttons):
                if b == "Explain" and explaining:
                    ew = tw(explaining, 11.5, 600) + 20
                    bx -= ew
                    rect(p, bx, ry + 23, ew, 22, 11, "accentSoft")
                    text(p, bx + 10, ry + 23, explaining, 11.5, "accentHi", 600, h=22)
                else:
                    bw_ = tw(b, 11.5, 600) + 32
                    bx -= bw_
                    button(p, bx, ry + 23, b, "ghost", h=22, w=bw_, size=11.5)
                    at["btn"][("refused", b)] = (bx + bw_ / 2, ry + 34)
                bx -= 8
        yy += rh * len(refusals) + 16
    line(p, cx, yy - 4, cx + cw, yy - 4, "border")
    pw = tw("Pause sync", 12.5, 600) + 54
    yy += row(yy, "Sending and receiving", "A pause lasts until you resume, across restarts.",
              lambda v: button(p, cx + cw - pw, v + 6, "Pause sync", "ghost", "pause", h=32, w=pw, size=12.5), pw)

    def dropdown(v):
        rect(p, cx + cw - 110, v + 6, 110, 32, 8, "surface", "border")
        text(p, cx + cw - 110 + 12, v + 6, "Off", 12.5, "#c9cdd8", h=32)
        icon(p, "chev_down", cx + cw - 16, v + 22, 14, "muted")
    yy += row(yy, "Speed limit", "How fast this computer sends and receives, such as 5 MB/s.", dropdown, 110)
    at["end"] = yy
    if pointer_at:
        bx, by = at["btn"][pointer_at]
        if tip and pointer_at[0] in ("refused", "own"):   # under its line, as S06 has it
            tooltip(p, bx + 40 - tw(tip, 12) - 24, by + 22, tip)
        elif tip:   # left of the button, over the middle of the line under it (above it, for the last)
            last = copies and pointer_at[0] == copies[-1]["name"]
            tooltip(p, bx - 50 - tw(tip, 12) - 24, by - 52 if last else by + 20, tip)
        pointer(p, bx + 4, by + 2)
    return at


def page_region(**kw):
    """The page's content, from its title to its foot."""
    at = measure(lambda p: page(p, **kw))
    return (PAGE_REGION_X, PAGE_Y + 56, PAGE_REGION_W, at["end"] - PAGE_Y - 56 + 6)


# ------------------------------------------------------------------ the pairing's dialogs
DLG_W = 560


def status_h(w, st):
    return 34 + para_h(w - 64, st[2], 12.5) + 14 if st[2] else 46


def status_box(p, x, y, w, st):
    """A result in the dialog: its glyph by its tone, its words and what it means."""
    tone, title, sub = st
    h = status_h(w, st)
    fill, stroke, ic, fg = {"warn": ("warnSoft", col("warn", 0.4), "attention", "warn"),
                            "ok": ("okSoft", col("ok", 0.4), "check", "ok"),
                            "wait": ("raised", "border", "sync", "accentHi")}[tone]
    rect(p, x, y, w, h, 10, fill, stroke)
    icon(p, ic, x + 22, y + 23, 15, fg, 1.8)
    text(p, x + 42, y + 12, title, 13.5, "text", 600, h=22, w=w - 56)
    if sub:
        para(p, x + 42, y + 36, w - 64, sub, 12.5, "#c9cdd8")
    return h


def pdialog_h(title=None, sub=None, rows=(), words=None, status=None):
    h = 64
    if sub:
        h += para_h(DLG_W - 56, sub, 13.5) + 12
    if rows:
        h += len(rows) * 40 + 16
    if words:
        h += 96 + 16
    if status:
        h += status_h(DLG_W - 56, status) + 16
    return h + 74


def pdialog(p, title, sub=None, rows=(), picked=None, words=None, words_hint=None, status=None,
            buttons=(("Cancel", "ghost"), ("Pair", "primary")), scrim=0.85, press=None, tip=None):
    """A pairing dialog in the middle of the window, X09's look: its question or title, `rows` (the
    computers found, name, address and a pill each, `picked` selected), the three words in their box
    and whose screen shows them too, a `status` (a result's tone, words and meaning), and its buttons,
    the primary one the default. Returns where its buttons are."""
    rect(p, 0, 0, W, R.H, 0, col("scrim", scrim))
    w = DLG_W
    h = pdialog_h(title, sub, rows, words, status)
    x, y = (W - w) / 2, (R.H - h) / 2
    shadow(p, x, y, w, h, 16, 28)
    rect(p, x, y, w, h, 16, "surface", "borderStrong")
    text(p, x + 28, y + 22, title, 18, "text", 700, w=w - 56)
    yy = y + 64
    if sub:
        yy = y + 56
        yy += para(p, x + 28, yy, w - 56, sub, 13.5, "#c9cdd8") + 12
    if rows:
        lx, lw = x + 28, w - 56
        rect(p, lx, yy, lw, len(rows) * 40, 10, "bg", "border")
        for i, (name, addr, pill_) in enumerate(rows):
            ry = yy + i * 40
            if name == picked:
                rect(p, lx + 5, ry + 4, lw - 10, 32, 7, "sel")
            if i:
                line(p, lx + 12, ry, lx + lw - 12, ry, "border")
            icon(p, "computer", lx + 24, ry + 20, 16, "accentHi" if name == picked else "muted")
            nw = text(p, lx + 42, ry, name, 13, "text", 600, h=40)
            text(p, lx + 42 + nw, ry, f" · {addr}", 12.5, "muted", h=40)
            if pill_:
                words_, fg, bg = pill_
                cw_ = tw(words_, 11.5, 600) + 18
                chip(p, lx + lw - 12 - cw_, ry + 9, words_, fg, bg, 22)
        yy += len(rows) * 40 + 16
    if words:
        rect(p, x + 28, yy, w - 56, 96, 12, "bg", "border")
        text(p, x + 28, yy + 10, words, 32, "text", 700, w=w - 56, h=52, align="center")
        text(p, x + 28, yy + 64, words_hint, 12, "muted", w=w - 56, h=20, align="center")
        yy += 96 + 16
    if status:
        yy += status_box(p, x + 28, yy, w - 56, status) + 16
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
        px_, py_ = at[press]
        if tip:
            tooltip(p, px_ - 20, py_ + 26, tip)
        pointer(p, px_ + 4, py_ + 4)
    return {"x": x, "y": y, "w": w, "h": h, "btn": at}


def dlg_region(**kw):
    h = pdialog_h(kw.get("title"), kw.get("sub"), kw.get("rows", ()), kw.get("words"), kw.get("status"))
    return ((W - DLG_W) / 2 - 20, (R.H - h) / 2 - 20, DLG_W + 40, h + 40)


def find_screen(me, rows, picked=None, words=None, other=None, status=None, buttons=None, press=None, title=None,
                tip=None, **page_kw):
    """Find computers' dialog over this computer's Sync page (R20.10): what it found, one picked,
    the three words, a result."""
    kw = {"title": title or "Find computers", "rows": rows, "picked": picked, "words": words,
          "words_hint": f"Check that {other} shows the same three words, then press Pair on both." if other else None,
          "status": status, "press": press, "tip": tip}
    if buttons:
        kw["buttons"] = buttons

    def draw(p):
        page(p, me, **page_kw)
        pdialog(p, **kw)
    return draw, dlg_region(**kw)


def request_screen(who, addr, words, status=None, buttons=None, press=None, title=None, sub=None, same_name=False,
                   **kw):
    """The pairing request over the library (X09, R20.10), or what takes its place."""
    dk = {"title": title or f"Pair with '{who}' at {addr}?",
          "sub": sub if sub is not None else "It gets your whole library and can change it on every computer.",
          "words": words, "words_hint": f"{who} shows the same three words", "status": status, "press": press,
          "buttons": buttons or (("Pair", "ghost"), ("Cancel", "primary"))}
    if not dk["sub"]:
        dk["sub"] = None

    def draw(p):
        R.l01_albums(p, sync=kw.get("card", "synced"))
        pdialog(p, scrim=0.75, **dk)
    return draw, dlg_region(**dk)


# ------------------------------------------------------------------ the desktop, no window open (R20.8)
TRAY_X = W - 150   # the tray's sync icon


def tray_screen(tip=None, note=None, press=False):
    """The desktop with no window of ours open, its tray icon the sync icon (R20.8); `tip`, the
    icon's tooltip; `note`, a notification above the tray: (title, words)."""
    def draw(p):
        R.desktop(p)
        for wx, wy, ww, wh in ((90, 90, 560, 400), (720, 436, 420, 210)):   # someone else's windows
            shadow(p, wx, wy, ww, wh, 10, 20)
            rect(p, wx, wy, ww, wh, 10, "#1a1d24", "#2a2e38")
            rect(p, wx, wy, ww, 30, 10, "#20242c")
            rect(p, wx, wy + 20, ww, 10, 0, "#20242c")
            for k in range(int((wh - 64) / 34)):
                rect(p, wx + 24, wy + 54 + k * 34, (ww - 48) * (0.9 - 0.1 * (k % 3)), 10, 5, "#272b34")
        bar = R.H - 44
        rect(p, 0, bar, W, 44, 0, "#0b0d11")
        line(p, 0, bar + 0.5, W, bar + 0.5, "borderStrong")
        for k in range(5):
            rect(p, 16 + k * 44, bar + 8, 28, 28, 7, "#20242c")
        icon(p, "sync", TRAY_X, bar + 22, 17, "#c9cdd8", 1.7)
        icon(p, "volume", TRAY_X + 36, bar + 22, 17, "#c9cdd8", 1.7)
        text(p, TRAY_X + 58, bar, "4:12 PM", 12.5, "#c9cdd8", h=44, w=80, align="right")
        if tip:
            tooltip(p, W - 20 - tw(tip, 12) - 24, bar - 40, tip)
        if note:
            title, words = note
            nw, nx = 380, W - 16 - 380
            nh = 44 + para_h(nw - 70, words, 12.5)
            ny = bar - 14 - nh
            shadow(p, nx, ny, nw, nh, 12, 18)
            rect(p, nx, ny, nw, nh, 12, "raised", "borderStrong")
            rect(p, nx + 16, ny + 16, 30, 30, 9, R.grad(nx + 16, ny + 16, nx + 46, ny + 46,
                                                         [(0, "cyan"), (0.55, "accent"), (1, "pink")]))
            icon(p, "sync", nx + 31, ny + 31, 16, "#ffffff", 1.8)
            text(p, nx + 58, ny + 12, title, 13.5, "text", 700, h=22, w=nw - 90)
            icon(p, "close", nx + nw - 20, ny + 22, 12, "muted")
            para(p, nx + 58, ny + 36, nw - 70, words, 12.5, "#c9cdd8")
            if press:
                pointer(p, nx + 300, ny + 22)
        elif press:
            pointer(p, TRAY_X + 2, bar + 24)
    return draw, (W - PW, R.H - 400, PW, 400)


# ------------------------------------------------------------------ the music folder's card (L39)
def card_screen(state, tip=None, said=None):
    def draw(p):
        R.l01_albums(p, sync=state)
        if said:   # the card's own line, a library still arriving
            R.sidebar(p, "Albums", fold=True, sync=state, said=said)
        if tip:
            tooltip(p, 24, R.CARD[1] - 40, tip)
            pointer(p, R.SIDE_W - 60, R.CARD[1] + 10)   # on the icon, clear of the line under it
    return draw


CARD_REGION = (0, R.CARD[1] - 12, R.SIDE_W - 1, R.CARD[3] + 24)
CARD_TIP_REGION = (0, R.CARD[1] - 48, R.SIDE_W - 1, R.CARD[3] + 60)


# ------------------------------------------------------------------ the frame
def caption(p, fid, step, name, say):
    """The frame's id the owner quotes ("Q4-2"), the option, the question; one line on what it shows."""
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


def P(comp, what, draw, region, note="", k=None, inset=None, x=None, y=TOP, w=PW):
    """A panel: `comp`'s screen, `region` of what `draw` paints, `w` wide, under its heading (the
    computer's name in its colour, and what the panel shows), and a note under it; `inset`, a smaller
    part of the same computer's screen beside the note: (draw, region, k, its label)."""
    return {"comp": comp, "what": what, "draw": draw, "region": region, "note": note, "k": k, "inset": inset,
            "x": x, "y": y, "w": w}


def draw_panel(p, pn):
    x, y, w = pn["x"], pn["y"], pn["w"]
    icon(p, "computer", x + 9, y + 10, 16, CCOL[pn["comp"]], 1.6)
    nw = text(p, x + 24, y, pn["comp"], 14, "text", 700, h=20)
    text(p, x + 24 + nw + 10, y + 1, pn["what"], 12.5, "muted", h=20, w=w - 34 - nw)
    rx, ry, rw, rh = pn["region"]
    k = pn["k"] or w / rw
    zy = y + 26
    room = FOOT - zy - (pn.get("note_room") or 0)
    if rh * k > room:   # taller than the room: cut at the foot, as if scrolled
        rh = room / k
    zoomed(p, x, zy, (rx, ry, rw, rh), pn["draw"], k)
    if pn.get("right"):   # a lone panel: its inset and note in a column at its right
        nx = x + w + 24
        nwid = W - 20 - nx
        ny = zy
        if pn["inset"]:
            idraw, iregion, ik, ilabel = pn["inset"]
            ik = min(ik, nwid / iregion[2])
            text(p, nx, ny, ilabel.upper(), 10, "faint", 700, h=16, w=nwid)
            zoomed(p, nx, ny + 18, iregion, idraw, ik)
            ny += 18 + iregion[3] * ik + 16
        if pn["note"]:
            ny += para(p, nx, ny, nwid, pn["note"], 12.5, "#c9cdd8")
        if ny > FOOT + 4:
            PROBLEMS.append(("note past the foot", pn["note"][:40]))
        return
    ny = zy + rh * k + 12
    nx, nwid = x, w
    if pn["inset"]:
        idraw, iregion, ik, ilabel = pn["inset"]
        text(p, x, ny, ilabel.upper(), 10, "faint", 700, h=16, w=iregion[2] * ik)
        zoomed(p, x, ny + 18, iregion, idraw, ik)
        if ny + 18 + iregion[3] * ik > FOOT + 2:
            PROBLEMS.append(("inset past the foot", pn["comp"]))
        nx, nwid = x + iregion[2] * ik + 18, w - iregion[2] * ik - 18
    if pn["note"]:
        nh = para(p, nx, ny, nwid, pn["note"], 12.5, "#c9cdd8")
        if ny + nh > FOOT + 4:
            PROBLEMS.append(("note past the foot", pn["note"][:40]))


def note_room(pn):
    w = pn["w"]
    h = 0
    if pn.get("right"):
        return 0
    if pn["note"]:
        nw = w - (pn["inset"][1][2] * pn["inset"][2] + 18 if pn["inset"] else 0)
        h = para_h(nw, pn["note"], 12.5) + 16
    if pn["inset"]:
        h = max(h, 18 + pn["inset"][1][3] * pn["inset"][2] + 16)
    return h


def frame(q, n, slug, step, say, *panels):
    """A frame of question `q`: its panels side by side (or one, `w` wide, with its note at its
    right when it is alone and narrower than the frame)."""
    xs = [PX, PX + PW + GAP]
    for i, pn in enumerate(panels):
        if pn["x"] is None:
            pn["x"] = xs[i]
        pn["note_room"] = note_room(pn)
    FRAMES.append({"q": q, "n": n, "slug": slug, "step": step, "say": say, "panels": panels})


def draw_frame(p, fr):
    rect(p, 0, 0, W, R.H, 0, "bg")
    caption(p, f"{fr['q']}-{fr['n']}", fr["step"], QUESTIONS[fr["q"]], fr["say"])
    for pn in fr["panels"]:
        draw_panel(p, pn)


def side(pn):
    """A lone panel at the left, larger, its note in a column at its right."""
    pn["x"], pn["w"], pn["right"] = PX, 760, True
    return pn


# ------------------------------------------------------------------ Q4: a removed computer
LAPTOP_AWAY = [seen("Desktop", "Dec 9"), seen("Studio-PC", "Dec 9"), seen("Media-PC", "Dec 9")]
DESKTOP_OTHERS = [on("Studio-PC"), on("Media-PC")]
REMOVED_LINE = ("A computer at 192.168.1.41 tried to connect as Laptop, which was unpaired", "14 tries, last 4:42 PM")
UNPAIRED_NOTICE = ("warn", "Desktop unpaired this computer on Dec 11",
                   "It no longer syncs with the others. The music stays here; Find computers pairs it again.")
LAPTOP_REFUSED = [refused_by("Desktop"), refused_by("Studio-PC"), refused_by("Media-PC")]


def q4():
    d_before = {"me": "Desktop", "copies": [seen("Laptop", "Dec 9"), on("Studio-PC"), on("Media-PC")],
                "pointer_at": ("Laptop", "Unpair"), "tip": "Take Laptop out of sync on every copy"}
    l_before = {"me": "Laptop", "copies": LAPTOP_AWAY}
    frame("Q4", 1, "before", "Before",
          "Desktop unpairs Laptop while Laptop is away; Laptop, asleep since Dec 9, still lists the others.",
          P("Desktop", "unpairs Laptop, 9:05 AM", lambda p: page(p, **d_before), page_region(**d_before),
            "Studio-PC and Media-PC hear the removal and drop Laptop's line. Today, any copy Laptop calls "
            "refuses it and tells it only \"not accepted\" (A8.6)."),
          P("Laptop", "asleep since Dec 9, wakes at 4:10 PM", lambda p: page(p, **l_before), page_region(**l_before),
            "Laptop still holds its key and its list of copies. On waking it calls each of them."))
    l_told = {"me": "Laptop", "notice": UNPAIRED_NOTICE, "card": None}
    d_after = {"me": "Desktop", "copies": DESKTOP_OTHERS}
    frame("Q4", 2, "a-told", "Option A",
          "The refusal hands Laptop the signed removal: it checks it, stops, and says who unpaired it; its card's "
          "sync icon goes.",
          P("Laptop", "after its first call, 4:10 PM", lambda p: page(p, **l_told), page_region(**l_told),
            "Laptop checked the removal's signature against Desktop's key in its own cluster, then stopped calling.",
            inset=(card_screen(None), CARD_REGION, 1.0, "Its card: no sync icon")),
          P("Desktop", "the same as after the unpair", lambda p: page(p, **d_after), page_region(**d_after),
            "Nothing is listed under Refused: Laptop called once, was handed the removal and stopped. Studio-PC and "
            "Media-PC look the same."))
    d_b = {"me": "Desktop", "copies": DESKTOP_OTHERS, "refusals": [REMOVED_LINE + (("Dismiss",), None)]}
    l_b = {"me": "Laptop", "copies": LAPTOP_REFUSED}
    frame("Q4", 3, "b-never-told", "Option B",
          "Never told: every copy refuses Laptop for good; Laptop keeps calling and only ever reads \"refused\".",
          P("Laptop", "at 4:42 PM, and from then on", lambda p: page(p, **l_b), page_region(**l_b),
            "Each line reads as S08's do. Laptop is never told why: only the refusing copies' pages say it was "
            "unpaired.", inset=(card_screen("stopped"), CARD_REGION, 1.0, "Its card keeps its sync icon")),
          P("Desktop", "lists Laptop's tries", lambda p: page(p, **d_b), page_region(**d_b),
            "The same line on Studio-PC and Media-PC, its count growing at each call. With no Explain, Dismiss only "
            "hides it until the next try."))
    d_c1 = {"me": "Desktop", "copies": DESKTOP_OTHERS, "refusals": [REMOVED_LINE + (("Explain", "Dismiss"), None)],
            "pointer_at": ("refused", "Explain"), "tip": R.EXPLAIN_TIP}
    frame("Q4", 4, "c-explain", "Option C",
          "Told only after Explain: Laptop reads \"refused\", as in B, until someone presses Explain on a copy "
          "that refused it.",
          P("Desktop", "Explain on Laptop's refusal", lambda p: page(p, **d_c1), page_region(**d_c1),
            "Someone has to be at Desktop (or Studio-PC, or Media-PC), open its Sync page and press Explain."),
          P("Laptop", "until then", lambda p: page(p, **l_b), page_region(**l_b),
            "Until Explain, the same as B: Laptop keeps calling and each copy keeps counting its tries."))
    d_c2 = {"me": "Desktop", "copies": DESKTOP_OTHERS,
            "refusals": [REMOVED_LINE + (("Explain", "Dismiss"), "Explaining · 9 min left")]}
    frame("Q4", 5, "c-told", "Option C, then",
          "Laptop's next call within Explain's 10 minutes is handed the removal: it stops as in A.",
          P("Laptop", "its next call, 4:43 PM", lambda p: page(p, **l_told), page_region(**l_told),
            "The same as A from here on, only later, and only once someone pressed Explain.",
            inset=(card_screen(None), CARD_REGION, 1.0, "Its card: no sync icon")),
          P("Desktop", "explaining", lambda p: page(p, **d_c2), page_region(**d_c2),
            "Studio-PC and Media-PC still list Laptop's tries until each is dismissed there."))


# ------------------------------------------------------------------ Q7: leaving on its own
LAPTOP_COPIES = [on("Desktop"), on("Studio-PC"), seen("Media-PC", "yesterday")]
OWN_ROW = ("Unpair this computer", "Take it out of this library's sync on every copy. The music stays here.", "Unpair")
OWN_TIP = "Leave sync on every copy, as each hears of it"


def q7():
    l1 = {"me": "Laptop", "copies": LAPTOP_COPIES, "pointer_at": ("Desktop", "Unpair"),
          "tip": "Take Desktop out of sync on every copy"}
    frame("Q7", 1, "before", "Before",
          "Laptop is going to someone else. Its Sync page unpairs the others, but has nothing to unpair itself.",
          P("Laptop", "Settings › Sync, today", lambda p: page(p, **l1), page_region(**l1),
            "Each Unpair removes another computer. Laptop's owner can't take Laptop itself out of the cluster from "
            "here: today, only another copy can."),
          P("Desktop", "lists Laptop", lambda p: page(p, me="Desktop", copies=[on("Laptop"), on("Studio-PC"),
                                                                                   seen("Media-PC", "yesterday")]),
            page_region(me="Desktop", copies=[on("Laptop"), on("Studio-PC"), seen("Media-PC", "yesterday")]),
            "Desktop's page unpairs Laptop. The question is whether Laptop can do it from Laptop."))
    l2 = {"me": "Laptop", "copies": LAPTOP_COPIES, "own": OWN_ROW, "pointer_at": ("own", "Unpair"), "tip": OWN_TIP}
    frame("Q7", 2, "a-own-line", "Option A",
          "\"Unpair this computer\" on a line of its own, after Name and port: a signed self-removal.",
          side(P("Laptop", "its own line", lambda p: page(p, **l2), page_region(**l2),
                 "Unpair here signs a removal of Laptop's own key and sends it to every copy it can reach; the rest "
                 "hear it from them (R20.9). The music stays on Laptop.")))
    l3 = {"me": "Laptop", "own": None, "card": None,
          "notice": ("warn", "This computer left sync on Dec 11",
                     "The music stays here. Find computers pairs it again, with a new key.")}
    d3 = {"me": "Desktop", "copies": [on("Studio-PC"), seen("Media-PC", "yesterday")]}
    frame("Q7", 3, "a-left", "Option A, then",
          "Laptop is out: its list is empty and its card's sync icon is gone; each copy drops its line as it hears.",
          P("Laptop", "after Unpair", lambda p: page(p, **l3), page_region(**l3),
            "Its music is untouched, and its card loses its sync icon as a removed computer's does (Q4).", inset=(card_screen(None), CARD_REGION, 1.0, "Its card")),
          P("Desktop", "heard it at once", lambda p: page(p, **d3), page_region(**d3),
            "Laptop's line is gone. Media-PC, away, drops it when it next connects to any copy."))
    d4 = {"me": "Desktop", "copies": [on("Laptop"), on("Studio-PC"), seen("Media-PC", "yesterday")],
          "pointer_at": ("Laptop", "Unpair"), "tip": "Take Laptop out of sync on every copy"}
    l4 = {"me": "Laptop", "copies": LAPTOP_COPIES}
    frame("Q7", 4, "b-from-another", "Option B",
          "Only other copies can unpair it: Laptop's owner goes to Desktop and presses Unpair on Laptop's line.",
          P("Laptop", "nothing to press", lambda p: page(p, **l4), page_region(**l4),
            "Laptop's page stays as today. Once Desktop unpairs it, Laptop hears of it as Q4 decides."),
          P("Desktop", "unpairs Laptop", lambda p: page(p, **d4), page_region(**d4),
            "Fine with another computer at hand. A computer whose others are gone can't leave: next frame."))
    m5 = {"me": "Media-PC", "copies": [], "card": "look", "empty": "No other copies: you unpaired them all"}
    frame("Q7", 5, "b-lone-survivor", "Option B, alone",
          "The lone survivor: Media-PC, whose other computers are gone, unpaired them all and can never leave.",
          side(P("Media-PC", "the last copy of its cluster", lambda p: page(p, **m5), page_region(**m5),
                 "Media-PC stays the cluster of one: its sync log grows, its card keeps a sync icon that says "
                 "\"No other computer reachable\", and turning Sync off only pauses that.",
                 inset=(card_screen("look", "No other computer reachable"), CARD_TIP_REGION, 1.6, "Its card"))))
    l6 = {"me": "Laptop", "card": None,
          "notice": ("sync", "This computer forgot its sync on Dec 11",
                     "The other copies weren't told. The music stays here.")}
    d6 = {"me": "Desktop", "copies": [seen("Laptop", "Dec 11"), on("Studio-PC"), seen("Media-PC", "yesterday")]}
    frame("Q7", 6, "c-forget-locally", "Option C",
          "Forget locally, no record: Laptop drops its own cluster, and the others still list it.",
          P("Laptop", "after its button", lambda p: page(p, **l6), page_region(**l6),
            "Nothing is signed or sent: Laptop forgets its cluster and its sync log.",
            inset=(card_screen(None), CARD_REGION, 1.0, "Its card")),
          P("Desktop", "a week later", lambda p: page(p, **d6), page_region(**d6),
            "Laptop stays listed, \"Last seen Dec 11\", on every copy, its entries kept for it, until someone "
            "presses Unpair on it there. Should they meet, Laptop no longer knows them."))


# ------------------------------------------------------------------ Q9: room
WORDS9 = "maple · drift · onion"
ROWS_L = [("Desktop", IP["Desktop"], None), ("Studio-PC", IP["Studio-PC"], None)]


def q9():
    lf = find_screen("Laptop", ROWS_L, "Desktop", WORDS9, "Desktop", press="Pair", copies=[], card=None)
    dr = request_screen("Laptop", IP["Laptop"], WORDS9, press="Pair")
    frame("Q9", 1, "before", "Before",
          "Laptop, its music folder empty, pairs with Desktop, whose library is 212 GB; Laptop's disk has 180 GB free.",
          P("Laptop", "Find computers, Desktop picked", *lf,
            "Neither side knows the other's size until both press Pair (R20.10). Laptop's room rule keeps 5 GB "
            "free (R20.19)."),
          P("Desktop", "the request", *dr, "Desktop's owner checks the words and presses Pair."))
    st_l = ("warn", "Not enough room: 212 GB needed, 180 GB free",
            "Pairing ended before anything was written, here or on Desktop.")
    la = find_screen("Laptop", ROWS_L, "Desktop", status=st_l, buttons=(("Close", "primary"),), copies=[], card=None)
    da = request_screen("Laptop", IP["Laptop"], None, title="Pairing with Laptop ended", sub="",
                        status=("warn", "Laptop hasn't room: 212 GB needed, 180 GB free",
                                "Nothing changed here. Laptop isn't added."), buttons=(("Close", "primary"),))
    frame("Q9", 2, "a-ends", "Option A",
          "Not enough room: the pairing ends before anything is written on either side, and both say why.",
          P("Laptop", "after both pressed Pair", *la,
            "Laptop stays unpaired, its folder empty, with no log or cluster written. Free space, then pair again."),
          P("Desktop", "its request, in its place", *da,
            "Desktop's list of copies doesn't change, and no other copy hears of Laptop."))
    ok_rows = [("Desktop", IP["Desktop"], ("Paired", "ok", "okSoft")), ("Studio-PC", IP["Studio-PC"], None)]
    lr = find_screen("Laptop", ok_rows, "Desktop", status=("ok", "Paired with Desktop: 212 GB needed, 640 GB free",
                                                            "The library arrives an album at a time."),
                     buttons=(("Done", "primary"),), copies=[], card=None)
    dr2 = {"me": "Desktop", "copies": [{"tone": "ok", "name": "Laptop",
                                         "rest": [(" · Online · Sending 8,310 songs", "muted")]},
                                        on("Studio-PC"), on("Media-PC")]}
    frame("Q9", 3, "a-with-room", "Option A, with room",
          "With room (a 640 GB disk free), the size shows beside \"Paired\" in pairing's last step, and filling "
          "starts.",
          P("Laptop", "pairing's last step", *lr, "",
            inset=(card_screen(("receiving", 0.02), said="12 songs · 1 album · 84 MB"), CARD_REGION, 1.0, "Its card, filling")),
          P("Desktop", "Laptop added", lambda p: page(p, **dr2), page_region(**dr2),
            "Laptop is in the cluster, and every copy hears of it."))
    lb = card_screen("stopped", "Stopped: disk nearly full. 37 GB more needed.", said="6,680 songs · 468 albums · 175 GB")
    db = {"me": "Desktop", "copies": [{"tone": "ok", "name": "Laptop",
                                       "rest": [(" · Online · 1,630 songs to send", "muted")]},
                                      on("Studio-PC"), on("Media-PC")]}
    frame("Q9", 4, "b-joins-waits", "Option B",
          "It joins anyway: the library fills Laptop's disk to its floor, then waits under #179's stop.",
          P("Laptop", "hours later", lb, (0, 300, PW, 412),
            "175 GB arrived, then the room rule stopped it (R20.19). It goes on by itself once 37 GB more is free."),
          P("Desktop", "Laptop is a copy", lambda p: page(p, **db), page_region(**db),
            "Laptop is in the cluster with 1,630 songs still to come; it can change the library in the meantime."))
    c_no = find_screen("Laptop", ROWS_L, "Desktop", copies=[], card=None,
                       status=("warn", "212 GB needed, 180 GB free",
                               "It stops when the disk is nearly full, 37 GB short."),
                       buttons=(("Cancel", "ghost"), ("Start", "primary")), title="Start syncing?")
    c_ok = find_screen("Laptop", ROWS_L, "Desktop", copies=[], card=None,
                       status=("ok", "212 GB needed, 640 GB free", ""),
                       buttons=(("Cancel", "ghost"), ("Start", "primary")), title="Start syncing?")
    frame("Q9", 5, "c-always-asks", "Option C",
          "It always asks, after both pressed Pair: Start or Cancel, with the sizes, room or not.",
          P("Laptop", "without room", *c_no,
            "Start joins as B does; Cancel ends as A does. Desktop waits on Laptop's answer."),
          P("Laptop", "with room", *c_ok, "The same question when there is room: one more press each pairing."))


# ------------------------------------------------------------------ Q11: another library
WORDS11 = "lemon · cabin · frost"


def q11():
    lf = find_screen("Laptop", ROWS_L, "Desktop", WORDS11, "Desktop", press="Pair", copies=[], card=None)
    dr = request_screen("Laptop", IP["Laptop"], WORDS11, press="Pair")
    frame("Q11", 1, "before", "Before",
          "Laptop's music folder holds a library of its own, set up apart (another library id); it pairs with "
          "Desktop.",
          P("Laptop", "1,020 songs of its own", *lf,
            "Joining two libraries is the first pairing of R20.22, which comes with #180. Until then, what does "
            "this do?"),
          P("Desktop", "the request", *dr, "Desktop doesn't know yet what Laptop's folder holds."))
    st = ("warn", "This folder holds another library", "Pairing it comes in a later version. Nothing changed.")
    la = find_screen("Laptop", ROWS_L, "Desktop", status=st, buttons=(("Close", "primary"),), copies=[], card=None)
    da = request_screen("Laptop", IP["Laptop"], None, title="Pairing with Laptop ended", sub="",
                        status=("warn", "Laptop's folder holds another library",
                                "Pairing it comes in a later version. Nothing changed."),
                        buttons=(("Close", "primary"),))
    frame("Q11", 2, "a-ends", "Option A",
          "After the words, the pairing ends on both sides, saying why; nothing is written.",
          P("Laptop", "after both pressed Pair", *la, "Laptop stays unpaired with its own library."),
          P("Desktop", "its request, in its place", *da, "Desktop's list of copies doesn't change."))
    st2 = ("warn", "This folder's library syncs with other computers",
           "Pairing it here comes in a later version. Nothing changed.")
    la2 = find_screen("Laptop", ROWS_L, "Desktop", status=st2, buttons=(("Close", "primary"),),
                      copies=[on("Media-PC")])
    da2 = request_screen("Laptop", IP["Laptop"], None, title="Pairing with Laptop ended", sub="",
                         status=("warn", "Laptop's library syncs with other computers",
                                 "Pairing it here comes in a later version. Nothing changed."),
                         buttons=(("Close", "primary"),))
    frame("Q11", 3, "a-another-cluster", "Option A, another cluster",
          "The same when Laptop's library is in another cluster (paired with Media-PC, say): it ends with words.",
          P("Laptop", "paired with Media-PC", *la2, "Laptop keeps syncing with Media-PC."),
          P("Desktop", "its request, in its place", *da2, "Desktop's list of copies doesn't change."))
    lb = {"me": "Laptop", "card": "look",
          "copies": [warn(n, "Another library: syncs in a later version") for n in ("Desktop", "Studio-PC")] +
          [warn("Media-PC", "Another library: syncs in a later version", pre=" · Last seen yesterday · ")]}
    db = {"me": "Desktop", "copies": [warn("Laptop", "Another library: syncs in a later version"),
                                      on("Studio-PC"), on("Media-PC")]}
    frame("Q11", 4, "b-joins-idle", "Option B",
          "It joins the cluster but syncs nothing till #180: each side lists the other, in amber.",
          P("Laptop", "in the cluster", lambda p: page(p, **lb), page_region(**lb),
            "Laptop's 1,020 songs and Desktop's 1,412 stay apart; Laptop can unpair the others, and they it."),
          P("Desktop", "lists Laptop", lambda p: page(p, **db), page_region(**db),
            "Once #180 lands, the waiting pairing becomes R20.22's first pairing on its own."))


# ------------------------------------------------------------------ Q13: no window open
WORDS13 = "piano · hazel · trout"


def q13():
    dt = tray_screen(tip="Fully synced")
    lw = find_screen("Laptop", ROWS_L, "Desktop", WORDS13, "Desktop", copies=[], card=None,
                     status=("wait", "Waiting for Desktop to press Pair", ""), buttons=(("Cancel", "ghost"),))
    frame("Q13", 1, "before", "Before",
          "Desktop runs with no window open (Keep running when no window is open, R20.8); Laptop asks to pair.",
          P("Desktop", "no window, its tray icon", *dt,
            "Its window was closed and released; only the tray icon shows, and music may be playing."),
          P("Laptop", "asks Desktop to pair", *lw, "A request unanswered for a minute closes (A8.8)."))
    win = request_screen("Laptop", IP["Laptop"], WORDS13)
    frame("Q13", 2, "a-window-opens", "Option A",
          "The window opens with the request on top, as if Open were chosen from the tray icon's menu.",
          P("Desktop", "its window, opened by the request", win[0], (180, 160, 920, 480),
            "The window comes up over whatever Desktop's owner was doing; what plays keeps playing."),
          P("Laptop", "waits", *lw, "Laptop waits as before; the minute runs from its Pair."))
    nt = tray_screen(note=("Pairing request", "Laptop at 192.168.1.41 asks to pair. Click to answer."), press=True)
    frame("Q13", 3, "b-notification", "Option B",
          "A tray notification; clicking it opens the window with the request, as in A.",
          P("Desktop", "the notification", *nt,
            "Unclicked, it goes with the system's notifications, and the request closes after its minute."),
          P("Laptop", "waits", *lw, "If no one clicks in the minute, Laptop's request closes as unanswered."))
    lc = find_screen("Laptop", ROWS_L, "Desktop", copies=[], card=None,
                     status=("warn", "Desktop is busy", "Open its window there, then press Find computers again."),
                     buttons=(("Close", "primary"),))
    frame("Q13", 4, "c-busy", "Option C",
          "Answered \"busy\": Desktop shows nothing, and Laptop is told to open Desktop's window first.",
          P("Desktop", "nothing changes", *dt, "Desktop answers busy without showing anything (as A8.8's ignored keys)."),
          P("Laptop", "right after Pair", *lc, "Laptop's owner walks to Desktop, opens its window and starts again."))


# ------------------------------------------------------------------ Q14: an address added
VPN = "10.8.0.6:22718"
WORDS14 = "glide · ruby · mango"
S_COPIES = [on("Desktop"), on("Laptop")]


def addr_line(buttons=("Remove",)):
    return {"tone": "faint", "name": VPN, "rest": [(" · Not paired with this library", "muted")], "buttons": buttons}


def add_dialog(p):
    page(p, "Studio-PC", copies=S_COPIES)
    rect(p, 0, 0, W, R.H, 0, col("scrim", 0.7))
    w, h = 460, 196
    x, y = (W - w) / 2, (R.H - h) / 2
    shadow(p, x, y, w, h, 16, 28)
    rect(p, x, y, w, h, 16, "surface", "borderStrong")
    text(p, x + 28, y + 22, "Add by address", 18, "text", 700, w=w - 56)
    R.field(p, x + 28, y + 58, w - 56, "Host and port", VPN, changed=True, mono=True)
    fy = y + h - 64
    line(p, x, fy, x + w, fy, "border")
    button(p, x + w - 28 - 100, fy + 14, "Add", "primary", w=100, h=36)
    button(p, x + w - 28 - 100 - 12 - 100, fy + 14, "Cancel", "ghost", w=100, h=36)
    pointer(p, x + w - 28 - 50 + 4, fy + 34)


def q14():
    s1 = {"me": "Studio-PC", "copies": S_COPIES + [addr_line()]}
    frame("Q14", 1, "before", "Before",
          "Studio-PC adds Media-PC by address, over a VPN; Media-PC's copy isn't paired, and today its line just "
          "says so.",
          P("Studio-PC", "adds an address", add_dialog, (W / 2 - 250, R.H / 2 - 118, 500, 236),
            "Media-PC's music folder is a copy of nothing yet, or of another library; mDNS doesn't cross the VPN, "
            "so Find computers can't hear it."),
          P("Studio-PC", "its line, today", lambda p: page(p, **s1), page_region(**s1),
            "\"Not paired with this library\": nothing on the line pairs it, so the address leads nowhere."))
    rows = [("Desktop", IP["Desktop"], ("Paired", "muted", "raised")),
            ("Laptop", IP["Laptop"], ("Paired", "muted", "raised")),
            ("Media-PC", VPN, ("Added", "accentHi", "accentSoft"))]
    sa = find_screen("Studio-PC", rows, "Media-PC", WORDS14, "Media-PC", copies=S_COPIES)
    mr = request_screen("Studio-PC", "10.8.0.2", WORDS14, card=None)   # its address on the VPN
    frame("Q14", 2, "a-listed", "Option A",
          "The address is asked its name and listed with Find's results, ready to pick; pairing goes on as usual.",
          P("Studio-PC", "Find computers, Media-PC picked", *sa,
            "Added by address, Media-PC is listed by its name and the address typed; its pill tells it from those "
            "heard."),
          P("Media-PC", "the request", *mr, "Media-PC's request is the usual one (X09), with Studio-PC's address on the "
            "VPN."))
    s3 = {"me": "Studio-PC", "copies": S_COPIES + [addr_line(("Pair", "Remove"))], "pointer_at": (VPN, "Pair"),
          "tip": "Pair with the computer at this address"}
    sb = find_screen("Studio-PC", [("Media-PC", VPN, None)], "Media-PC", WORDS14, "Media-PC",
                     title="Pair with Media-PC", copies=S_COPIES + [addr_line(("Pair", "Remove"))])
    frame("Q14", 3, "b-pair-button", "Option B",
          "A Pair button on the address's line; it opens the words for that address alone.",
          P("Studio-PC", "Pair on the address's line", lambda p: page(p, **s3), page_region(**s3),
            "The address stays in the list of copies, as a line with no name, until it is paired or removed."),
          P("Studio-PC", "after Pair", *sb, "Media-PC's request is the same as in A."))


# ------------------------------------------------------------------ Q15: Pair again
WORDS15 = "bison · amber · quote"
NEW_KEY = ("A computer at 192.168.1.41 tried to connect as Laptop, with a new key", "3 tries, last 10:42 AM")


def q15():
    s1 = {"me": "Studio-PC", "copies": [warn("Laptop", "Laptop has a new key. Pair it again.",
                                             pre=" · Last seen yesterday · "), on("Desktop")],
          "refusals": [NEW_KEY + (("Pair again", "Explain", "Dismiss"), None)], "pointer_at": ("refused", "Pair again"),
          "tip": "Pair with this computer and its new key"}
    l1 = {"me": "Laptop", "port": "22800", "copies": [refused_by("Studio-PC"), refused_by("Desktop")]}
    frame("Q15", 1, "before", "Before",
          "Studio-PC refused Laptop's new key. The refusal came from 192.168.1.41:51644, Laptop's outgoing port, not "
          "its own.",
          P("Studio-PC", "Pair again on the refused line (S06)", lambda p: page(p, **s1), page_region(**s1),
            "Pair again has to reach Laptop's listening port, which the refusal doesn't carry."),
          P("Laptop", "listens on 22800", lambda p: page(p, **l1), page_region(**l1),
            "Laptop's owner moved its port to 22800, so Studio-PC's own port, 22718, doesn't reach it."))
    sa = find_screen("Studio-PC", [("Laptop", f"{IP['Laptop']}:22800", ("Same key", "ok", "okSoft"))], "Laptop",
                     WORDS15, "Laptop", title="Pair with Laptop again", **{k: v for k, v in s1.items()
                                                                           if k not in ("pointer_at", "tip", "me")})
    lr = request_screen("Studio-PC", IP["Studio-PC"], WORDS15, card=None)
    frame("Q15", 2, "a-by-key", "Option A",
          "Find the copy whose key matches the refused fingerprint, else the refused host on this computer's own port.",
          P("Studio-PC", "after Pair again", *sa,
            "Of the copies it hears, Laptop at :22800 has the refused key. Had none had it, Studio-PC would try "
            "192.168.1.41:22718."),
          P("Laptop", "the request", *lr, "Pairing takes Laptop's new key in place, keeping its plays and history "
            "(R20.12)."))
    sb = find_screen("Studio-PC", [("Laptop", f"{IP['Laptop']}:22718", None)], None, title="Pair with Laptop again",
                     status=("warn", "Couldn't reach 192.168.1.41:22718",
                             "Laptop may listen on another port. Pair from Laptop, or Add by address…"),
                     buttons=(("Close", "primary"),), **{k: v for k, v in s1.items()
                                                         if k not in ("pointer_at", "tip", "me")})
    frame("Q15", 3, "b-fallback-only", "Option B",
          "Only the fallback: the refused host on Studio-PC's own port. It works when Laptop keeps 22718, not here.",
          P("Studio-PC", "after Pair again", *sb,
            "With the usual port on both it opens the words as in A; a moved port, a VPN's address or NAT defeat it."),
          P("Laptop", "unchanged", lambda p: page(p, **l1), page_region(**l1),
            "Laptop still reads \"refused\"; its owner pairs from here instead."))
    s4 = {"me": "Studio-PC", "copies": s1["copies"], "refusals": [NEW_KEY + (("Explain", "Dismiss"), None)]}
    l4 = {"me": "Laptop", "port": "22800", "copies": [
        warn("Studio-PC", "Studio-PC knows this computer by another key", hint="Pair it again",
             buttons=("Pair", "Unpair")), refused_by("Desktop")], "pointer_at": ("Studio-PC", "Pair"),
        "tip": "Pair with Studio-PC again"}
    frame("Q15", 4, "c-dropped", "Option C",
          "Drop Pair again from S06: the refused line has Explain and Dismiss; Laptop pairs from S08's Pair.",
          P("Studio-PC", "no Pair again", lambda p: page(p, **s4), page_region(**s4),
            "Studio-PC's owner presses Explain, then goes to Laptop."),
          P("Laptop", "Pair, once Studio-PC explains (S08)", lambda p: page(p, **l4), page_region(**l4),
            "Laptop knows its own port and finds Studio-PC as any pairing does; the words come up on both."))


BUILDERS = (q4, q7, q9, q11, q13, q14, q15)


# ------------------------------------------------------------------ the sheets
def sheets(out):
    """Contact sheets, four frames to a sheet, each question's frames on its own sheets."""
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


def main(filters):
    R.QGuiApplication(sys.argv[:1])
    out = R.OUT / "pairing"
    out.mkdir(exist_ok=True)
    for b in BUILDERS:
        b()
    for fr in FRAMES:
        if filters and fr["q"] not in filters:
            continue
        name = f"pairing/{fr['q']}-{fr['n']}-{fr['slug']}"
        del PROBLEMS[:]
        R.render(name, lambda p, fr=fr: draw_frame(p, fr))
        print(name, *(f"\n    {k}: {w}" for k, w in sorted(set(PROBLEMS))))
    if not filters:
        for name, files in sheets(out):
            print("sheets/" + name, *files)


if __name__ == "__main__":
    main(sys.argv[1:])

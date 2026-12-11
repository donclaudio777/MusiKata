"""Draws the sync conflicts' decision aids: every case of R20.21 and R20.22, and the combinations
the rules make possible, as labelled frames, each one picture.

    python docs/mockups/src/conflicts.py [case-filter ...]

These are aids for the owner's decisions on #176, not the app's mockups: render.py's own screens
are untouched, and the frames go to docs/mockups/conflicts/, indexed by its README. Each case is a
sequence: Before (what each computer did, apart), Settled automatically (R20.21's middle column, as
A8.11 merges), Listed and a Result per choice. Listed is Needs attention as the owner decided on
#176: its Sync chip chosen, a grid of problems, one a row in words with the pills of the computers
involved, and the selected problem's panel at the right, one row per distinct value (a radio mark,
or a checkbox for files at one path), checked where it is what every computer holds, the pin on
this computer's own choice, a pill per computer that chose it, and Apply. Each case is on a computer
that took part, one whose choice lost where there is one. A Result is that panel with a row chosen and Apply pressed, then the grid
afterwards. Where the model leaves a case open, each plausible option is its own labelled sequence.
Every frame has "What each computer holds": the four computers' files, the fields in question and
their trash, what changed since the frame before marked, and `check` holds every sequence to
Principle 5: a file leaves a computer only for its trash or another place.
"""

import copy
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import render as R  # noqa: E402
from render import W, button, icon, line, para, pointer, rect, tooltip, tw  # noqa: E402

PROBLEMS = []   # what a frame cut short or drew past its room: (where, what), reported after drawing


def _text(p, x, y, s, size=13, color="text", weight=400, w=2000, h=None, align="left", mono=False, middle=False):
    """render.text, noting any text it has to cut short to fit."""
    if R.tw(s, size, weight, mono) > w + 0.5:
        PROBLEMS.append(("cut", s))
    return _render_text(p, x, y, s, size, color, weight, w, h, align, mono, middle)


_render_text = R.text
R.text = text = _text

COMPS = ("Desktop", "Laptop", "Media-PC", "Studio-PC")
GH = "Lumen Drift/Glass Harbor/"
SH = GH + "03 Small Hours.flac"
GHF = GH + "01 Glass Harbor.flac"
SINGLES = "Lumen Drift/Singles/Small Hours.flac"
GH19 = "Lumen Drift/Glass Harbor (2019)/03 Small Hours.flac"
FAV = "Favourites/Small Hours.flac"
CASES = []


# ------------------------------------------------------------------ what each computer holds
def F(path, id_, **f):
    """A file: its path, who it is (`id_`, its sound: a move keeps it, a new rip changes it) and the
    fields in question."""
    return {"path": path, "id": id_, "f": {k.replace("_", " "): v for k, v in f.items()}}


def st(*files, trash=()):
    return {c: {"files": copy.deepcopy(list(files)), "trash": copy.deepcopy(list(trash)), "off": False}
            for c in COMPS}


def ch(s, comps, *fns):
    """`s` with each of `fns` done on each of `comps` ("all" for every computer)."""
    s = copy.deepcopy(s)
    for c in (COMPS if comps == "all" else comps):
        for fn in fns:
            fn(s[c])
    return s


def find(h, id_, path=None):
    for x in h["files"]:
        if x["id"] == id_ and (path is None or x["path"] == path):
            return x
    return None


def setf(id_, path=None, **f):
    def fn(h):
        x = find(h, id_, path)
        if x:
            x["f"].update({k.replace("_", " "): v for k, v in f.items()})
    return fn


def mv(id_, path, frm=None):
    def fn(h):
        x = find(h, id_, frm)
        if x:
            x["path"] = path
    return fn


def add(file):
    def fn(h):
        if not find(h, file["id"], file["path"]):
            h["files"].append(copy.deepcopy(file))
    return fn


def tr(id_, path=None):
    """Move to trash: the file leaves its place for this computer's trash."""
    def fn(h):
        x = find(h, id_, path)
        if x:
            h["files"].remove(x)
            h["trash"].append(x)
    return fn


def off(flag=True):
    def fn(h):
        h["off"] = flag
    return fn


def check(cid, frames):
    """Principle 5 across each frame and the one it is compared with: a file a computer held leaves
    it only for its trash or another place (its sound, `id`, found again), and a trash keeps what it
    holds."""
    for fr in frames:
        a, b = fr["base"], fr["s"]
        for c in COMPS:
            for x in a[c]["files"]:
                here = any(y["id"] == x["id"] for y in b[c]["files"])
                trashed = sum(y["id"] == x["id"] for y in b[c]["trash"]) > sum(y["id"] == x["id"] for y in a[c]["trash"])
                assert here or trashed, f"{cid} {fr['slug']}: {c} lost {x['path']} ({x['id']})"
            for x in a[c]["trash"]:
                assert any(y["id"] == x["id"] and y["path"] == x["path"] for y in b[c]["trash"]), \
                    f"{cid} {fr['slug']}: {c}'s trash lost {x['path']}"




# ------------------------------------------------------------------ the frame's parts
CAP_H = 88
AX, AW = 20, 680          # the app's part
GX, GW = 20, 296          # its grid of problems
PX, PW = 328, 372         # the selected problem's panel, docked at the grid's right
HX, HW = 720, 540         # what each computer holds
TOP, BOTTOM = 122, 792    # the app's part under its label
# each computer's own colour, the same in every frame: distinct in the dark theme, none of them the
# red of errors or the green of progress
CCOL = {"Desktop": "#60a5fa", "Laptop": "#f59e0b", "Media-PC": "#c084fc", "Studio-PC": "#2dd4bf"}


def step_words(step):
    """A step's words, without the number its frame's id carries ("3 · Listed" → "Listed")."""
    return re.sub(r"^\d+ · ", "", step)


def caption(p, fid, name, step, say):
    """The frame's id the owner quotes ("C1b-3"), then its step's words and the case's name."""
    rect(p, 0, 0, W, CAP_H, 0, "side")
    line(p, 0, CAP_H - 0.5, W, CAP_H - 0.5, "borderStrong")
    iw = tw(fid, 17, 800) + 22
    rect(p, 20, 9, iw, 28, 8, "accentSoft", "accent")
    text(p, 20, 9, fid, 17, "text", 800, w=iw, h=28, align="center")
    x = 20 + iw + 14
    x += text(p, x, 10, step_words(step), 15, "accentHi", 700, h=26) + 14
    text(p, x, 10, name, 15, "text", 600, h=26, w=W - 20 - x)
    para(p, 20, 46, W - 40, say, 13, "#c9cdd8")


def label(p, x, y, words, w=2000):
    text(p, x, y, words.upper(), 10.5, "faint", 700, h=18, w=w)
    return y + 22


def wrap(s, size, w, weight=400):
    """`s` cut into lines no wider than `w`, at spaces."""
    out, cur = [], ""
    s = re.sub(r"\b(\d+) ", "\\1\u00a0", s)   # a count stays with its noun ("2 computers")
    for word in s.split(" "):
        t = (cur + " " + word) if cur else word
        if cur and tw(t, size, weight) > w:
            out.append(cur)
            cur = word
        else:
            cur = t
    return out + [cur]


def fields_w(f, old):
    x = 0.0
    for k, v in f["f"].items():
        changed = old is not None and old["f"].get(k) != v
        x += tw(k + " ", 11.5) + tw(v, 11.5, 700 if changed else 400) + 12 + (2 if changed else 0)
    return x - 12


def holdings(p, s, base, screen):
    """The four computers, what each holds: its files (path, then the fields in question), what left a
    place since the frame before (struck, and where it went), and its trash; what changed marked. A
    file's fields go on a line of their own where they don't fit beside its path."""
    y = label(p, HX, 100, "What each computer holds")
    for c in COMPS:
        h, b = s[c], base[c]
        rows = []
        for x in h["files"]:
            old = find(b, x["id"], x["path"])
            moved = old is None and find(b, x["id"]) is not None
            back = old is None and not moved and any(t["id"] == x["id"] for t in b["trash"] + h["trash"])
            rows.append(("file", x, old, "moved here" if moved else "back" if back else "new" if old is None else None))
        for x in b["files"]:
            if not find(h, x["id"], x["path"]):
                gone = "to its trash" if not find(h, x["id"]) else "moved"
                rows.append(("gone", x, None, gone))
        newtrash = h["trash"][len(b["trash"]):]
        for x in h["trash"]:
            rows.append(("trash", x, None, "new" if x in newtrash else None))
        if not h["trash"]:
            rows.append(("empty", None, None, None))

        def two(kind, x, old, note):
            if kind == "file":
                need = (22 + tw(x["path"], 11.5, 600 if note else 400, True) + 12 + fields_w(x, old)
                        + (10 + tw(note, 11) if note else 0))
                return bool(x["f"] or note) and need > HW - 8
            if kind == "trash":
                return bool(x["f"]) and 22 + 16 + tw("Trash: " + x["path"], 11.5, 400, True) + 10 + fields_w(x, None) > HW - 8
            return False
        nl = sum(2 if two(*r) else 1 for r in rows)
        ph = 30 + 19 * nl + 6
        if h["off"]:
            p.setOpacity(0.42)
        rect(p, HX, y, HW, ph, 10, "surface", "border")
        icon(p, "computer", HX + 18, y + 15, 14, CCOL[c], 1.9)
        nw = text(p, HX + 32, y + 5, c, 13, "text", 700, h=20)
        if c == screen:
            text(p, HX + 32 + nw + 8, y + 5, "this screen", 11, "faint", h=20)
        if h["off"]:
            p.setOpacity(1)
            words = h["off"] if isinstance(h["off"], str) else "Offline"   # or why it isn't in step, "Not paired"
            ow = tw(words, 11, 600) + 22
            rect(p, HX + HW - 12 - ow, y + 6, ow, 20, 10, "raised", "borderStrong")
            text(p, HX + HW - 12 - ow, y + 6, words, 11, "muted", 600, w=ow, h=20, align="center")
            p.setOpacity(0.42)
        ry = y + 28
        for kind, x, old, note in rows:
            xx = HX + 22
            split = two(kind, x, old, note)
            if kind == "empty":
                icon(p, "trash", xx + 4, ry + 9, 12, "faint")
                text(p, xx + 16, ry, "Trash: empty", 11.5, "faint", h=18)
            elif kind == "trash":
                icon(p, "trash", xx + 4, ry + 9, 12, "accentHi" if note else "muted")
                if note:
                    rect(p, HX + 9, ry + 6, 6, 6, 3, "accent")
                xx += 16 + text(p, xx + 16, ry, "Trash: " + x["path"], 11.5, "accentHi" if note else "muted",
                                h=18, mono=True, w=HW - 60)
                if split:
                    ry += 19
                    xx = HX + 38
                fields(p, xx + 10, ry, x, None, "faint")
            elif kind == "gone":
                fw = text(p, xx, ry, x["path"], 11.5, "faint", h=18, mono=True)
                line(p, xx, ry + 9.5, xx + fw, ry + 9.5, "faint", 1)
                text(p, xx + fw + 10, ry, "gone: " + note, 11, "faint", h=18)
            else:
                if note:
                    rect(p, HX + 9, ry + 6, 6, 6, 3, "accent")
                fw = text(p, xx, ry, x["path"], 11.5, "accentHi" if note else "text", 600 if note else 400, h=18,
                          mono=True)
                fx = xx + fw
                if split:
                    ry += 19
                    fx = HX + 26
                fx = fields(p, fx + 12, ry, x, old, "#c9cdd8") if x["f"] else fx
                if note:
                    fx += 10 + text(p, fx + 10, ry, note, 11, "accentHi", h=18)
                if fx > HX + HW - 8:
                    PROBLEMS.append(("too wide", x["path"]))
            ry += 19
        p.setOpacity(1)
        y += ph + 8
    if y + 20 > R.H - 4:
        PROBLEMS.append(("too tall", "what each computer holds"))
    rect(p, HX + 4, y + 7, 6, 6, 3, "accent")
    text(p, HX + 16, y, "changed since the frame before      struck: gone from that place", 11, "faint", h=20)


def fields(p, x, y, f, old, fg):
    """A file's fields in question, a value changed since the frame before in the accent."""
    for k, v in f["f"].items():
        changed = old is not None and old["f"].get(k) != v
        x += text(p, x, y, k + " ", 11.5, "faint", h=18)
        x += text(p, x, y, v, 11.5, "accentHi" if changed else fg, 700 if changed else 400, h=18) + 12
        if changed:
            rect(p, x - 9, y + 6, 5, 5, 2.5, "accent")
            x += 2
    return x - 12


def did(p, y, acts, note=None):
    """What each computer did: its name, the time, what it did."""
    for comp, when, words in acts:
        rect(p, AX, y, AW, 36, 9, "surface", "border")
        icon(p, "computer", AX + 18, y + 18, 15, CCOL[comp], 1.9)
        nw = text(p, AX + 34, y, comp, 13, "text", 700, h=36)
        text(p, AX + 34 + nw + 10, y, when, 12, "faint", h=36, mono=True)
        text(p, AX + 150, y, words, 12.5, "#c9cdd8", h=36, w=AW - 160)
        y += 42
    if note:
        y += 4 + para(p, AX, y + 4, AW, note, 12, "muted")
    return y + 12


def notes(p, y, lines_):
    for ln in lines_:
        rect(p, AX + 2, y + 8, 5, 5, 2.5, "accent")
        y += para(p, AX + 14, y, AW - 14, ln, 12.5, "#c9cdd8") + 8
    return y + 6


def history(p, y, entries, who="Studio-PC", x=AX, w=AW):
    """Change history on `who`: each entry, its time and its Undo; the newest first, marked. As many
    of the newest as there is room for, three at most: the rest are as the frames before show. Where
    the column is narrow, an entry's words wrap and its time goes under them."""
    y = label(p, x, y, f"{who}'s Change history", w)
    narrow = w < 400
    for words, when, new in entries[:3]:
        if words.startswith(f"From {who}: "):   # its own change, not one received
            words = words[len(who) + 7].upper() + words[len(who) + 8:]
        lines_ = wrap(words, 12.5, w - 32 - 76, 600 if new else 400) if narrow else [words]
        eh = 10 + 19 * len(lines_) + 16 + 6 if narrow else 34
        if y + eh > BOTTOM:
            break
        rect(p, x, y, w, eh, 8, "accentSoft" if new else "surface", "accent" if new else "border")
        icon(p, "undo", x + 16, y + 17, 13, "accentHi" if new else "muted")
        if narrow:
            for i, ln in enumerate(lines_):
                text(p, x + 32, y + 7 + 19 * i, ln, 12.5, "text" if new else "#c9cdd8", 600 if new else 400, h=19,
                     w=w - 32 - 76)
            text(p, x + 32, y + 7 + 19 * len(lines_), when, 11, "faint", h=16)
        else:
            text(p, x + 32, y, words, 12.5, "text" if new else "#c9cdd8", 600 if new else 400, h=34, w=w - 180)
            text(p, x + w - 150, y, when, 11.5, "faint", h=34, w=60, align="right")
        button(p, x + w - 68, y + 5, "Undo", "ghost", h=24, w=58, size=11.5)
        y += eh + 4
    return y + 6


# ------------------------------------------------------------------ the grid and the panel
def cpill(p, x, y, comp):
    """A computer's pill: its name in its own colour on a soft fill of it; returns its width."""
    w = tw(comp, 11, 600) + 16
    rect(p, x, y, w, 20, 10, R.col(CCOL[comp], 0.16), R.col(CCOL[comp], 0.5))
    text(p, x, y, comp, 11, CCOL[comp], 600, w=w, h=20, align="center")
    return w


def pills_w(comps):
    return sum(tw(c, 11, 600) + 16 for c in comps) + 5 * max(0, len(comps) - 1)


def pills(p, x_right, y, comps):
    x = x_right - pills_w(comps)
    for c in comps:
        x += cpill(p, x, y, c) + 5


def here_pin(p, cx, cy, color="accentHi"):
    """"You are here": a map pin, its point at the foot."""
    d = R.QPainterPath()
    d.moveTo(cx, cy + 7)
    d.cubicTo(cx - 2.5, cy + 3.5, cx - 5.5, cy + 0.5, cx - 5.5, cy - 2.5)
    d.arcTo(R.QRectF(cx - 5.5, cy - 8, 11, 11), 180, -180)
    d.cubicTo(cx + 5.5, cy + 0.5, cx + 2.5, cy + 3.5, cx, cy + 7)
    p.setPen(R.Qt.NoPen)
    p.setBrush(R.col(color))
    p.drawPath(d)
    rect(p, cx - 2, cy - 4.5, 4, 4, 2, "bg")


def grid_lines(P, w):
    """A grid row's words, wrapped, and where its pills go: beside the title (0), beside the words'
    last line (1) or on a line of their own (2); and the row's height."""
    inner = w - 28
    one = (tw(P["song"], 13, 600) + (tw(" · " + P["artist"], 12.5) if P["artist"] else 0) + tw(": " + P["words"], 12.5)
           + 16 + pills_w(P["comps"]))
    if one <= inner:   # room for it all: one line, the pills at its right end
        return [], -1, 40
    words = wrap(P["words"], 12.5, inner)
    title_w = tw(P["song"], 13, 600) + (tw(" · " + P["artist"], 12.5) if P["artist"] else 0)
    pw_ = pills_w(P["comps"])
    at = 0 if title_w + 12 + pw_ <= inner else 1 if tw(words[-1], 12.5) + 12 + pw_ <= inner else 2
    return words, at, 8 + 20 + 19 * len(words) + (24 if at == 2 else 0) + 8


def grid(p, x, y, w, rows, sel, bottom=BOTTOM):
    """Needs attention's grid of sync problems, one a row: the song, then the problem in words, the
    pills of the computers involved at the row's right; `sel` highlighted. As many rows as fit, then
    "…and N more". Returns its height."""
    hs = [grid_lines(P, w)[2] for P in rows]
    room = bottom - y - 12
    n = len(rows)
    while sum(hs[:n]) + (26 if n < len(rows) else 0) > room:
        n -= 1
    gh = 6 + sum(hs[:n]) + (26 if n < len(rows) else 0) + 6
    rect(p, x, y, w, gh, 12, "surface", "border")
    ry = y + 6
    for i, P in enumerate(rows[:n]):
        words, at, rh = grid_lines(P, w)
        if P is sel:
            rect(p, x + 5, ry + 1, w - 10, rh - 2, 8, "sel", "accent")
        elif i and rows[i - 1] is not sel:
            line(p, x + 12, ry - 0.5, x + w - 12, ry - 0.5, "border")
        if at == -1:
            tx = x + 14 + text(p, x + 14, ry + 10, P["song"], 13, "text", 600, h=20)
            if P["artist"]:
                tx += text(p, tx, ry + 10, " · " + P["artist"], 12.5, "muted", h=20)
            text(p, tx, ry + 10, ": " + P["words"], 12.5, "#c9cdd8", h=20)
            pills(p, x + w - 14, ry + 10, P["comps"])
            ry += rh
            continue
        tx = x + 14 + text(p, x + 14, ry + 8, P["song"], 13, "text", 600, h=20,
                           w=w - 28 - (pills_w(P["comps"]) + 12 if at == 0 else 0))
        if P["artist"]:
            text(p, tx, ry + 8, " · " + P["artist"], 12.5, "muted", h=20,
                 w=x + w - 14 - tx - (pills_w(P["comps"]) + 12 if at == 0 else 0))
        for j, ln in enumerate(words):
            text(p, x + 14, ry + 28 + 19 * j, ln, 12.5, "#c9cdd8", h=19, w=w - 28)
        py = ry + 8 if at == 0 else ry + 28 + 19 * (len(words) - 1) if at == 1 else ry + 28 + 19 * len(words) + 2
        pills(p, x + w - 14, py, P["comps"])
        ry += rh
    if n < len(rows):
        text(p, x + 14, ry, f"…and {len(rows) - n} more", 12.5, "accentHi", 600, h=24)
    return gh


def kind_menu(rows):
    kinds = {}
    for P in rows:
        kinds[P["kind"]] = kinds.get(P["kind"], 0) + 1
    return [("All", {"check": True, "num": str(len(rows))})] + [(k, {"num": str(n)}) for k, n in kinds.items()]


OTHER_KINDS = (("Names", 3), ("Albums", 3))   # Needs attention's other problems, the same in every frame


def sync_chips(p, x, y, w, n, chosen="Sync"):
    """Needs attention's chips, each its word and its count (R2.8: "All (57)", a chip at 0 its word
    alone), All the others' sum, as the sidebar's badge; Sync's `n`, the sync problems the grid lists,
    chosen, with its ▾: it opens a menu of All and each kind, and a kind chosen keeps its count. On
    one line that scrolls sideways, as R.attention_filters's, the chosen chip in view. Returns where
    the grid starts and the Sync chip's place."""
    total = n + sum(k for _, k in OTHER_KINDS)
    chips = [("All", total)] + list(OTHER_KINDS)
    lab = R.chip_label(chosen, n)
    cw = tw(lab, 12, 600) + 38
    widths = [tw(R.chip_label(nm, k), 12, 500) + 18 + 8 for nm, k in chips]
    cx = x - max(0, sum(widths) + cw - w)   # scrolled sideways as far as the chosen chip needs
    p.save()
    p.setClipRect(R.QRectF(x, y - 2, w, 32))
    for nm, k in chips:
        cx += R.chip(p, cx, y, R.chip_label(nm, k), "muted", "surface", 28, border="border", size=12, weight=500) + 8
    p.restore()
    rect(p, cx, y, cw, 28, 14, "accentSoft")
    text(p, cx + 10, y, lab, 12, "text", 600, h=28)
    icon(p, "chev_down", cx + cw - 15, y + 14, 11, "accentHi", 1.9)
    return y + 38, (cx, cw)


def first_w(v):
    k = v[0]
    return (tw(v[1], 13, 600) if k == "text" else 5 * 13.5 if k == "stars" else tw(v[1], 12.5) if k == "place"
            else tw(v[1], 12.5, 600) if k == "file" else 18 + tw("Moved to trash", 12.5) if k == "trash" else 30)


def prow(r, w):
    """A panel row's lines and whether its pills go beside the value's first line; its height."""
    if r[0] == "group":
        return [], True, 24
    v, comps, sub = r
    subs = wrap(sub, 11.5, w - 64) if sub else []
    side = 54 + first_w(v) + 12 + pills_w(comps) + 10 <= w
    n = 1 + (v[0] == "file") + len(subs) + (0 if side or not comps else 1)
    return subs, side, 14 + 20 * n + (4 if v[0] == "cover" else 0)


def panel_h(P, w):
    rows = sum(prow(r, w - 36)[2] + 6 for r in P["rows"])
    heads = len(wrap(P["head"], 13.5, w - 36 - 24, 700))
    return 16 + 66 + 10 + 32 + 20 * (heads - 1) + rows + (26 if P["also"] else 0) + 10 + 32 + 16


def value(p, x, y, v):
    """A value drawn as what it is, its first line's box at (x, y, ..., 20)."""
    k = v[0]
    if k == "text":
        text(p, x, y, v[1], 13, "text", 600, h=20)
    elif k == "stars":
        R.stars(p, x, y + 10, v[1])
    elif k == "place":
        fw = text(p, x, y, v[1], 12.5, "accentHi", h=20)
        line(p, x, y + 17.5, x + fw, y + 17.5, R.col("accentHi", 0.45), 1)
    elif k == "file":
        text(p, x, y, v[1], 12.5, "text", 600, h=20)
        icon(p, "play", x + 6, y + 30, 11, "accent")
        text(p, x + 16, y + 20, v[2], 11.5, "muted", h=20)
    elif k == "trash":
        icon(p, "trash", x + 7, y + 10, 14, "muted")
        text(p, x + 20, y, "Moved to trash", 12.5, "text", h=20)
    elif k == "cover":
        R.art(p, x, y - 2, 26, v[1], 4)


def pins(P, screen):
    """The rows the pin marks: those carrying `screen`'s own pill, its own choice (a value it set, a file
    it added, a place it moved the song to, its trash or its edit); none where it took no part."""
    return {i for i, r in enumerate(P["rows"]) if r[0] != "group" and screen in r[1]}


def row_order(P, screen):
    """The panel's rows in the owner's order, within each group: the pinned row (this computer's own
    choice) first, then the row every computer holds now (the checked one, if it isn't the pinned
    one), then the rest, the latest change first (`latest`, the computers latest first; else as
    written). Where nothing is pinned it starts with the row held now."""
    here = pins(P, screen)

    def rank(i):
        late = [P["latest"].index(c) for c in P["rows"][i][1] if c in P["latest"]]
        return (min(late) if late else len(COMPS), i)
    out, seg = [], []
    for i, r in enumerate(P["rows"] + [("group", None)]):
        if r[0] == "group":
            out += (sorted((j for j in seg if j in here), key=rank)
                    + sorted((j for j in seg if j not in here and j in P["now"]), key=rank)
                    + sorted((j for j in seg if j not in here and j not in P["now"]), key=rank))
            if i < len(P["rows"]):
                out.append(i)
            seg = []
        else:
            seg.append(i)
    return out


def check_order(P, screen, order):
    """The order's rule, held: in each group, pinned rows, then held ones, then the rest."""
    here = pins(P, screen)
    tier = [0 if i in here else 1 if i in P["now"] else 2 for i in order if P["rows"][i][0] != "group"]
    groups = [[]]
    for i in order:
        if P["rows"][i][0] == "group":
            groups.append([])
        else:
            groups[-1].append(0 if i in here else 1 if i in P["now"] else 2)
    assert all(g == sorted(g) for g in groups), f"rows out of order: {tier}"


def panel(p, x, y, w, P, checked, screen, h=None, press=None):
    """The selected problem's panel: the song at the top, the problem's heading, a row per distinct
    value (its mark, the pin on this computer's own choice, the value, the pills of the computers
    that chose it), the song's other problems, Apply. Docked at full height `h`, else a card. Returns
    its height and where the pointer is on `press`, a button's words."""
    ph = h or panel_h(P, w)
    if h:
        rect(p, x, y, w, ph, 0, "side")
        line(p, x + 0.5, y, x + 0.5, y + ph, "border")
    else:
        rect(p, x, y, w, ph, 12, "side", "borderStrong")
    ix, iw = x + 18, w - 36
    yy = y + 16
    if P["seed"] is not None:
        R.art(p, ix, yy, 52, P["seed"], 7)
    else:
        rect(p, ix, yy, 52, 52, 7, "raised", "borderStrong")
        icon(p, "computer", ix + 26, yy + 26, 22, "muted")
    text(p, ix + 64, yy, P["song"] if P["artist"] else P["title"], 15, "text", 700, h=22, w=iw - 64)
    text(p, ix + 64, yy + 22, P["artist"] or P["sub"], 12, "muted", h=18, w=iw - 64)
    text(p, ix + 64, yy + 40, P["file"], 11.5, "faint", h=16, w=iw - 64, mono=bool(P["artist"]))
    yy += 66
    line(p, ix, yy + 0.5, ix + iw, yy + 0.5, "border")
    yy += 10
    icon(p, "attention", ix + 8, yy + 11, 14, "warn", 1.8)
    heads = wrap(P["head"], 13.5, iw - 24, 700)
    for j, ln in enumerate(heads):
        text(p, ix + 24, yy + 20 * j, ln, 13.5, "text", 700, h=22, w=iw - 24)
    yy += 32 + 20 * (len(heads) - 1)
    here = pins(P, screen)
    order = row_order(P, screen)
    check_order(P, screen, order)
    for i in order:
        r = P["rows"][i]
        subs, side, rh = prow(r, iw)
        if r[0] == "group":
            text(p, ix + 2, yy + 2, r[1], 12, "muted", 700, h=20, w=iw)
            yy += rh + 6
            continue
        v, comps, _ = r
        on = i in checked
        rect(p, ix, yy, iw, rh, 9, "accentSoft" if on else "surface", "accent" if on else "border")
        (R.checkbox if P["mark"] == "check" else R.radio)(p, ix + 12, yy + 9, on)
        if i in here:
            assert screen in comps, f"the pin on a row without {screen}'s pill"
            here_pin(p, ix + 41, yy + 17)
        else:
            assert screen not in comps, f"a row with {screen}'s pill unpinned"
        value(p, ix + 54, yy + 7, v)
        ly = yy + 7 + 20 * (1 + (v[0] == "file"))
        for s_ in subs:
            text(p, ix + 54, ly, s_, 11.5, "faint", h=20, w=iw - 64)
            ly += 20
        if comps:
            pills(p, ix + iw - 10, yy + 7 if side else ly, comps)
        yy += rh + 6
    if P["also"]:
        ax = ix + text(p, ix, yy, "Also: ", 12, "faint", h=22)
        for j, a in enumerate(P["also"]):
            if j:
                ax += text(p, ax, yy, "  ·  ", 12, "faint", h=22)
            fw = text(p, ax, yy, a, 12, "accentHi", h=22, w=ix + iw - ax)
            line(p, ax, yy + 18, ax + fw, yy + 18, R.col("accentHi", 0.45), 1)
            ax += fw
        yy += 26
    by = y + ph - 16 - 32 if h else yy + 10
    if not h and by + 48 > y + ph + 0.5:
        PROBLEMS.append(("too tall", "panel"))
    at = None
    bx = ix + iw
    for words in ("Apply",) + tuple(reversed(P["buttons"])):
        bw = tw(words, 12.5, 600) + 32
        bx -= bw
        if words == "Apply" and not checked:
            p.setOpacity(0.4)
        button(p, bx, by, words, "primary" if words == "Apply" else "ghost", h=32, w=bw, size=12.5)
        p.setOpacity(1)
        if press == words:
            rect(p, bx, by, bw, 32, 9, None, "accentHi", 1.6)
            at = (bx + bw * 0.6, by + 16)
        bx -= 8
    return ph, at


# ------------------------------------------------------------------ frames
def before(acts, s, base, note="None of them had seen the others' change: they were made apart.", step="1 · Before",
           say=None, slug="before", screen="Studio-PC"):
    return dict(step=step, slug=slug, say=say, s=s, base=base, app=("did", acts, note), screen=screen)


def settled(lines_, hist, s, base, step="2 · Settled automatically", say=None, slug="settled", screen="Studio-PC"):
    return dict(step=step, slug=slug, say=say, s=s, base=base, app=("auto", lines_, hist), screen=screen)


def listed(probs, s, sel=None, step="3 · Listed", say=None, slug="listed", screen="Studio-PC", opt=None, menu=False,
           hover=None, fill=True):
    """Needs attention on `screen`, Sync chosen: the grid (the case's problems among others, unless
    `fill` is off) and `sel`'s panel docked at its right; `menu`, the Sync chip's menu open;
    `hover`, (a panel button, its tooltip) under the pointer."""
    return dict(step=step, slug=slug, say=say, s=s, base=s, screen=screen,
                app=("listed", probs, sel or probs[0], opt, menu, hover, fill))


def result(P, chosen, after, hist, s, base, step, say, slug, screen="Studio-PC", press="Apply", tip=None,
           after_sel=None, before_=None, fill=True, after_note=None):
    """`P`'s panel with the rows `chosen` and `press` pressed, then the grid afterwards: the case's
    problems `after` (and the others), the row that took `P`'s place selected (`after_sel`, else
    found from `before_`, the case's problems before) and its panel; and the Change history."""
    rows_b = grid_rows(before_ or [P] + list(after), fill)
    rows_a = grid_rows(after, fill)
    nxt = after_sel or (rows_a[min(rows_b.index(P), len(rows_a) - 1)] if rows_a else None)
    return dict(step=step, slug=slug, say=say, s=s, base=base, screen=screen,
                app=("result", P, set(chosen), press, tip, rows_a, nxt, hist, after_note))


def event(acts, s, base, step, say, slug, note=None, hist=None, screen="Studio-PC"):
    return dict(step=step, slug=slug, say=say, s=s, base=base, app=("event", acts, note, hist), screen=screen)


def app_width(probs, s, sel, say, slug="app-width", n="3w", step="Listed, at the app's width"):
    """A frame outside the case's count (`n`, its id's suffix): the Listed step in the whole app window
    under the caption, as the regular mockups draw it, without "What each computer holds"."""
    return dict(step=step, slug=slug, say=say, s=s, base=s, n=n, app=("window", probs, sel))


def app_window(p, probs, sel, screen):
    """Needs attention with Sync chosen in the app's own window, `sel`'s panel docked at its right:
    the regular mockups' frame (L40's), its height the frame's under the caption."""
    x1 = W - PW
    R.window(p)
    R.sidebar(p, "Needs attention", attention="11", sync="look")
    R.header(p, "Needs attention", None, x1=x1, toggles=False, sort=None, search="Search", search_w=32)
    x0 = R.SIDE_W + 28
    gw = x1 - x0 - 28
    rows = grid_rows(probs)
    gy, _ = sync_chips(p, x0, 72, gw, len(rows))
    grid(p, x0, gy, gw, rows, sel, bottom=R.H - R.BAR_H - 12)
    py = 52
    panel(p, x1, py, PW, sel, sel["now"], screen, h=R.H - R.BAR_H - py)
    R.window_buttons(p)
    R.nowbar(p)


def grid_rows(probs, fill=True):
    return sorted(list(probs) + (FILLERS if fill else []), key=lambda P: P["key"])


def tip_at(p, at, words):
    below = at[1] + 20 + 30 <= R.H - 6   # under the pointer, else above it near the frame's foot
    tooltip(p, min(at[0] - 20, HX - 12 - tw(words, 12) - 24), at[1] + 20 if below else at[1] - 50, words)


def draw(p, cid, name, fr):
    R.rect(p, 0, 0, W, R.H, 0, "bg")
    caption(p, f"{cid}-{fr['n']}", name, fr["step"], fr["say"])
    screen = fr.get("screen", "Studio-PC")
    kind = fr["app"][0]
    y = 100
    at, tipw = None, None
    if kind == "did":
        _, acts, note = fr["app"]
        y = did(p, label(p, AX, y, "What each computer did, apart"), acts, note)
    elif kind == "auto":
        _, lines_, hist = fr["app"]
        y = notes(p, label(p, AX, y, "What the merge did, the same on every computer"), lines_)
        if hist:
            y = history(p, y, hist, screen)
    elif kind == "listed":
        _, probs, sel, opt, menu_, hover, fill = fr["app"]
        label(p, AX, y, f"{screen} · Needs attention" + (f" · {opt}" if opt else ""), AW)
        rows = grid_rows(probs, fill)
        gy, (cx, cw) = sync_chips(p, GX, TOP, GW, len(rows))
        y = gy + grid(p, GX, gy, GW, rows, sel)
        _, at = panel(p, PX, TOP, PW, sel, sel["now"], screen, h=BOTTOM - TOP, press=hover[0] if hover else None)
        tipw = hover[1] if hover else None
        if menu_:
            R.menu(p, cx + cw - 180, TOP + 32, 180, kind_menu(rows), hover="All")   # over the grid, clear of the panel
            at = (cx + cw - 22, TOP + 16)
    elif kind == "result":
        _, P, chosen, press, tip, rows_a, nxt, hist, after_note = fr["app"]
        label(p, PX, y, f"Pressed on {screen}", PW)
        ph, at = panel(p, PX, TOP, PW, P, chosen, screen, press=press)
        tipw = tip
        label(p, GX, y, f"Afterwards on {screen}", GW)
        gy, _ = sync_chips(p, GX, TOP, GW, len(rows_a))
        if rows_a:
            y = gy + grid(p, GX, gy, GW, rows_a, nxt, bottom=BOTTOM - 150) + 12
        else:
            rect(p, GX, gy, GW, 52, 8, None, "border", dash=[3, 3])
            para(p, GX + 14, gy + 8, GW - 28, after_note or "Nothing left to settle: Sync's grid is empty.",
                 12.5, "muted")
            y = gy + 64
        if hist:
            y = history(p, y, hist, screen, GX, GW)
        if nxt is not None:
            ny = TOP + ph + 12
            nh = panel_h(nxt, PW)
            label(p, PX, ny, "Afterwards: the row selected next", PW)
            p.save()   # where it is taller than the room left, cut at the frame's foot, as if scrolled
            p.setClipRect(R.QRectF(PX - 2, ny + 20, PW + 4, BOTTOM - ny - 20))
            panel(p, PX, ny + 22, PW, nxt, nxt["now"], screen)
            p.restore()
            if ny + 22 + nh > BOTTOM:
                rect(p, PX, BOTTOM - 1, PW, 1, 0, "borderStrong")
    elif kind == "window":
        _, probs, sel = fr["app"]
        p.save()
        p.setClipRect(R.QRectF(0, CAP_H, W, R.H - CAP_H))
        p.translate(0, CAP_H)
        full = R.H
        R.H = full - CAP_H   # render.py's frame reads its height from H
        try:
            app_window(p, probs, sel, screen)
        finally:
            R.H = full
            p.restore()
        return
    elif kind == "event":
        _, acts, note, hist = fr["app"]
        y = did(p, label(p, AX, y, "Then"), acts, note)
        if hist:
            y = history(p, y + 4, hist, screen)
    if y > R.H - 4:
        PROBLEMS.append(("too tall", "the app's part"))
    holdings(p, fr["s"], fr["base"], screen)
    if at:
        if tipw:
            tip_at(p, at, tipw)
        pointer(p, at[0] + 4, at[1] + 4)


# each case's screen: a computer that took part, preferring one whose vote lost, so the pin (its own
# choice) and the check (what every computer holds) can sit on different rows
SCREEN = {"C1a": "Desktop", "C1b": "Desktop", "C1c": "Studio-PC", "C1d": "Desktop", "C1g": "Desktop", "C1e": "Desktop",
          "C1f": "Desktop", "C2a": "Laptop", "C2b": "Laptop", "C2c": "Studio-PC", "C2d": "Laptop", "C3a": "Desktop",
          "C3b": "Desktop", "C3c": "Desktop", "C4a": "Desktop", "C4b": "Desktop", "C4c": "Desktop", "C4d": "Desktop",
          "C4e": "Desktop", "C5a": "Desktop", "C5b": "Desktop", "C5c": "Desktop", "C6": "Laptop"}


def case(cid, name, frames):
    i = 0
    for fr in frames:
        if fr.get("screen", "Studio-PC") == "Studio-PC":   # a frame naming another computer keeps it
            fr["screen"] = SCREEN[cid]
        if "n" not in fr:   # a frame outside the count keeps its own suffix ("3w")
            i += 1
            fr["n"] = i
        fr["say"] = fr["say"] or ""
    check(cid, frames)
    CASES.append((cid, name, frames))


# ------------------------------------------------------------------ problems
def V(s):
    return ("text", s)


def STARS(n):
    return ("stars", n)


def PLACE(s):
    return ("place", s)


def FILE(name, details):
    return ("file", name, details)


TRASH = ("trash",)


def prob(song, words, rows, artist="Lumen Drift", file="03 Small Hours.flac", seed=11, kind="Changed", mark="radio",
         now=(0,), also=(), head=None, key=None, comps=None, buttons=(), title=None, sub=None, latest=()):
    """A sync problem: its grid row (the song, `words`, the pills of the computers involved) and its
    panel: a row per distinct value, (value, the computers that chose it[, a line under it]) or
    ("group", words); `now`, the rows checked as it opens (the value every computer holds); `also`,
    the song's other problems; `latest`, the computers whose changes are latest first, for the rows'
    order (`row_order`). The pin is the screen's own choice: `pins`."""
    rows = [r if r[0] == "group" or len(r) > 2 else (r[0], r[1], None) for r in rows]
    if comps is None:
        comps = tuple(c for c in COMPS if any(r[0] != "group" and c in r[1] for r in rows))
    return dict(song=song, artist=artist, words=words, rows=rows, file=file, seed=seed, kind=kind, mark=mark,
                now=set(now), also=tuple(also), head=head or words, comps=comps,
                key=key or f"{artist}/{song}", buttons=tuple(buttons), title=title, sub=sub,
                latest=tuple(latest))


def two_words(field, n):
    return f"{field} changed on two computers" if n == 2 else f"{field} changed on {n} computers"


def changed(field, vals, song="Small Hours", **kw):
    """A field changed on several computers: `vals`, (value, its computers[, a line under it]) each."""
    rows = [(V(v[0]) if isinstance(v[0], str) else v[0],) + tuple(v[1:]) for v in vals]
    n = len({c for v in vals for c in v[1]})
    return prob(song, two_words(field, n), rows, **kw)


FILLERS = [   # other songs' problems, so the grid reads as a list
    prob("Neap Tide", "Genre changed on two computers", [(V("Ambient"), ("Laptop",)), (V("Electronic"), ("Desktop",))],
         file="02 Neap Tide.flac", seed=131),
    prob("Low Orbit", "Moved on two computers", [(PLACE("Kestrel Union/Low Orbit/"), ("Media-PC",)),
                                                 (PLACE("Kestrel Union/Singles/"), ("Laptop",))],
         artist="Kestrel Union", file="01 Low Orbit.flac", seed=41, kind="Moved"),
    # a sync listing that isn't a conflict: a row per song, settled alone (its panel isn't drawn here)
    prob("Breakwater", "Missing on Desktop", [], artist="Hollow Coast", file="01 Breakwater.flac", seed=83,
         kind="Missing", now=(), comps=("Desktop",)),
    prob("Kindling", "Rating changed on two computers", [(STARS(4), ("Desktop",)), (STARS(2), ("Media-PC",))],
         artist="Mara Okafor", file="01 Kindling.flac", seed=149),
]


def H(*entries):
    return list(entries)


Y = "Year"
T0, T1, T2, T3, T4 = "10:02", "10:05", "10:07", "10:03", "10:04"


# ------------------------------------------------------------------ C1: the same field set two ways
def c1a():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(s0, ["Desktop"], setf("A", Year="2019")), ["Laptop"], setf("A", Year="2018"))
    s2 = ch(s0, "all", setf("A", Year="2018"))
    P = changed(Y, [("2018", ("Laptop",)), ("2019", ("Desktop",))])
    hist0 = H(("From Laptop: tags of 1 song", "10:06", False), ("From Desktop: tags of 1 song", "10:03", False))
    s_d = ch(s2, "all", setf("A", Year="2019"))
    case("C1a", "Same field, two computers, two values", [
        before([("Desktop", T0, "Edit tags: Year 2020 → 2019"), ("Laptop", T1, "Edit tags: Year 2020 → 2018"),
                ("Media-PC", "", "nothing"), ("Studio-PC", "", "nothing")], s1, s0,
               say="Desktop and Laptop each fix the year of Small Hours while apart, to different years."),
        settled(["Both changed Year, so they conflict. The latest change wins everywhere: Laptop's 2018 "
                 "(10:05 is later than 10:02).", "Desktop's own 2019 is replaced by 2018; Needs attention keeps "
                 "2019 as a value to choose, so nothing is lost (R20.21)."], hist0, s2, s1,
                say="Every computer ends with Laptop's 2018, the later change; Desktop's 2019 is kept only as a "
                    "choice in Needs attention."),
        listed([P], s2, menu=True,
               say="Desktop lists one problem, a row of the Sync grid; its panel has a row per value with whose it is: "
                   "2018, which every computer holds, checked; the pin on 2019, Desktop's own choice, which lost. The "
                   "Sync chip's menu is open."),
        app_width([P], s2, P, "C1a-3 at the app's own width: with room, each row is one line, and the pills sit "
                              "at its right end."),
        result(P, {0}, [], H(("Kept Laptop's Year for Small Hours", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: Laptop's 2018", "Apply with 2018, the value every computer holds, changes no file: the "
               "problem goes on every computer, and the choice is a Change history entry that Undo reverses.",
               "keep-laptops"),
        result(P, {1}, [], H(("Year 2019 for Small Hours, Desktop's", "11:00", True)) + hist0, s_d, s2,
               "5 · Choice: Desktop's 2019", "Apply with Desktop's 2019 checked writes 2019 on every computer, as an "
               "ordinary change that syncs; the problem goes everywhere.", "keep-desktops"),
    ])


def c1b():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(ch(s0, ["Desktop"], setf("A", Year="2019")), ["Laptop"], setf("A", Year="2018")), ["Media-PC"],
            setf("A", Year="2017"))
    s2 = ch(s0, "all", setf("A", Year="2017"))
    hist0 = H(("From Media-PC: tags of 1 song", "10:08", False), ("From Laptop: tags of 1 song", "10:06", False),
              ("From Desktop: tags of 1 song", "10:03", False))
    P = changed(Y, [("2017", ("Media-PC",)), ("2019", ("Desktop",)), ("2018", ("Laptop",))])
    after = lambda v: ch(s2, "all", setf("A", Year=v))  # noqa: E731
    case("C1b", "Same field, three computers, three values", [
        before([("Desktop", T0, "Edit tags: Year 2020 → 2019"), ("Laptop", T1, "Edit tags: Year 2020 → 2018"),
                ("Media-PC", T2, "Edit tags: Year 2020 → 2017"), ("Studio-PC", "", "nothing")], s1, s0,
               say="Three computers set the same field to three different years, none seeing the others."),
        settled(["A8.11 compares two entries at a time; whichever order a computer applies them in, the latest "
                 "stands: Media-PC's 2017 (10:07).", "Needs attention lists one problem for the song and field, "
                 "with every value and whose it is."], hist0, s2, s1,
                say="Every computer ends with 2017, the latest of the three."),
        listed([P], s2, say="One problem for the song and field: \"Year changed on 3 computers\", a row per value, "
                            "each with the pill of the computer that chose it; the pin marks Desktop's own 2019."),
        result(P, {0}, [], H(("Kept Media-PC's Year for Small Hours", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: Media-PC's 2017", "Apply with the value that won changes no file; the problem goes "
               "everywhere.", "keep-media-pcs"),
        result(P, {1}, [], H(("Year 2019 for Small Hours, Desktop's", "11:00", True)) + hist0, after("2019"), s2,
               "5 · Choice: Desktop's 2019", "Desktop's 2019 is written everywhere, a change of its own; the problem "
               "goes.", "keep-desktops"),
        result(P, {2}, [], H(("Year 2018 for Small Hours, Laptop's", "11:00", True)) + hist0, after("2018"), s2,
               "6 · Choice: Laptop's 2018", "Laptop's 2018 is written everywhere; the problem goes.", "keep-laptops"),
    ])


def c1c():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = s0
    for c, v in (("Laptop", "2018"), ("Studio-PC", "2017"), ("Desktop", "2019"), ("Media-PC", "2019")):
        s1 = ch(s1, [c], setf("A", Year=v))
    s2 = ch(s0, "all", setf("A", Year="2019"))
    hist0 = H(("From Media-PC: tags of 1 song", "10:08", False), ("From Desktop: tags of 1 song", "10:05", False),
              ("From Laptop: tags of 1 song", "10:02", False))
    P = changed(Y, [("2019", ("Desktop", "Media-PC")), ("2018", ("Laptop",)), ("2017", ("Studio-PC",))])
    after = lambda v: ch(s2, "all", setf("A", Year=v))  # noqa: E731
    case("C1c", "Same field, four computers: two agree, two differ", [
        before([("Laptop", "10:01", "Edit tags: Year 2020 → 2018"), ("Studio-PC", "10:03", "Edit tags: Year 2020 → 2017"),
                ("Desktop", "10:04", "Edit tags: Year 2020 → 2019"), ("Media-PC", "10:06", "Edit tags: Year 2020 → 2019")],
               s1, s0, say="All four set the year apart: Desktop and Media-PC both choose 2019, Laptop 2018, Studio-PC 2017."),
        settled(["The latest change is Media-PC's (10:06), so 2019 stands everywhere; Desktop's 2019 agrees with it.",
                 "Needs attention lists one problem; equal values are one row, with the pill of each computer that "
                 "chose it."], hist0, s2, s1,
                say="Every computer ends with 2019 because Media-PC's change is the latest; Desktop chose 2019 too."),
        listed([P], s2, say="One problem: 2019 is one row with Desktop's and Media-PC's pills, checked as every "
                            "computer holds it; the pin marks 2017, Studio-PC's own choice, which lost."),
        result(P, {0}, [], H(("Kept Year 2019 for Small Hours", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: 2019", "Apply with the value that won changes no file; the problem goes.", "keep-2019"),
        result(P, {1}, [], H(("Year 2018 for Small Hours, Laptop's", "11:00", True)) + hist0, after("2018"), s2,
               "5 · Choice: Laptop's 2018", "Laptop's 2018 is written everywhere.", "keep-laptops"),
        result(P, {2}, [], H(("Year 2017 for Small Hours, Studio-PC's", "11:00", True)) + hist0, after("2017"), s2,
               "6 · Choice: Studio-PC's 2017", "Studio-PC's own 2017 is written everywhere.", "keep-studio-pcs"),
    ])


def c1d():
    s0 = st(F(SH, "A", Year="2020", Genre="Pop"))
    s1 = ch(ch(s0, ["Desktop"], setf("A", Year="2019", Genre="Electronic")), ["Laptop"],
            setf("A", Year="2018", Genre="Ambient"))
    s2 = ch(s0, "all", setf("A", Year="2018", Genre="Ambient"))
    hist0 = H(("From Laptop: tags of 1 song", "10:06", False), ("From Desktop: tags of 1 song", "10:03", False))
    yr = changed(Y, [("2018", ("Laptop",)), ("2019", ("Desktop",))], also=("Genre changed on two computers",))
    gn = changed("Genre", [("Ambient", ("Laptop",)), ("Electronic", ("Desktop",))], also=("Year changed on two computers",))
    gn2 = changed("Genre", [("Ambient", ("Laptop",)), ("Electronic", ("Desktop",))])
    sy = ch(s2, "all", setf("A", Year="2019"))
    case("C1d", "Two fields of one song, each set two ways in one save", [
        before([("Desktop", T0, "Edit tags: Year 2019, Genre Electronic (one save)"),
                ("Laptop", T1, "Edit tags: Year 2018, Genre Ambient (one save)")], s1, s0,
               say="Desktop and Laptop each change Year and Genre of Small Hours in one save, differently."),
        settled(["Two entries, each setting both fields: Laptop's is the later, so 2018 and Ambient stand everywhere.",
                 "Needs attention lists one problem per field, though one save made both: Year and Genre are each a "
                 "row of the grid, each panel linking the other under Also."], hist0, s2, s1,
                say="Every computer ends with Laptop's 2018 and Ambient."),
        listed([yr, gn], s2, say="Two rows for one song, one per field; Year's panel links Genre's under Also."),
        result(yr, {1}, [gn2], H(("Year 2019 for Small Hours, Desktop's", "11:00", True)) + hist0, sy, s2,
               "4 · Choice: Year, Desktop's", "Desktop's 2019 is written everywhere; Genre stays listed, the row "
               "selected next.", "year-desktops", before_=[yr, gn]),
        result(gn2, {1}, [], H(("Genre Electronic for Small Hours, Desktop's", "11:01", True),
                               ("Year 2019 for Small Hours, Desktop's", "11:00", False)) + hist0,
               ch(sy, "all", setf("A", Genre="Electronic")), sy, "5 · Then: Genre, Desktop's",
               "Desktop's Electronic too: the song now has both fields as Desktop had them, two choices, two entries.",
               "then-genre-desktops"),
        result(yr, {0}, [gn2], H(("Kept Laptop's Year for Small Hours", "11:00", True)) + hist0, s2, s2,
               "6 · Choice: Year, Laptop's", "Keeping the value that won changes no file; Genre stays listed.",
               "year-laptops", before_=[yr, gn]),
    ])


def c1g():
    s0 = st(F(SH, "A", Year="2020", Genre="Pop"))
    s1 = ch(ch(s0, ["Desktop"], setf("A", Year="2019", Genre="Electronic")), ["Laptop"],
            setf("A", Year="2018", Genre="Ambient"))
    s2 = ch(s0, "all", setf("A", Year="2018", Genre="Electronic"))
    hist0 = H(("From Laptop: tags of 1 song", "10:06", False), ("From Desktop: tags of 1 song", "10:04", False))
    yr = changed(Y, [("2018", ("Laptop",)), ("2019", ("Desktop",))], also=("Genre changed on two computers",))
    gn = changed("Genre", [("Electronic", ("Desktop",)), ("Ambient", ("Laptop",))], also=("Year changed on two computers",))
    yr2 = changed(Y, [("2018", ("Laptop",)), ("2019", ("Desktop",))])
    gn2 = changed("Genre", [("Electronic", ("Desktop",)), ("Ambient", ("Laptop",))])
    case("C1g", "Two fields of one song, each set in its own save", [
        before([("Laptop", "10:01", "Edit tags: Genre Ambient"), ("Desktop", T0, "Edit tags: Year 2019"),
                ("Desktop", T3, "Edit tags: Genre Electronic"), ("Laptop", T1, "Edit tags: Year 2018")], s1, s0,
               say="The same two fields as C1d, but each changed in its own save, at different times."),
        settled(["Four entries, two conflicts: Year's latest is Laptop's (10:05), Genre's is Desktop's (10:03).",
                 "So the song ends with values from two computers: 2018 from Laptop, Electronic from Desktop."],
                hist0, s2, s1, say="Every computer ends with Laptop's Year and Desktop's Genre: each field has its own winner."),
        listed([yr, gn], s2,
               say="Two rows for one song, each field with its own winner; on Desktop, Year's panel pins its own 2019, "
                   "which lost, and checks Laptop's 2018; Genre's would pin and check Desktop's Electronic."),
        result(gn, {1}, [yr2], H(("Genre Ambient for Small Hours, Laptop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("A", Genre="Ambient")), s2, "4 · Choice: Genre, Laptop's",
               "Laptop's Ambient is written everywhere; Year stays listed until it is chosen too.",
               "genre-keep-laptops", before_=[yr, gn], after_sel=yr2),
        result(yr, {1}, [gn2], H(("Year 2019 for Small Hours, Desktop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("A", Year="2019")), s2, "5 · Choice: Year, Desktop's",
               "Desktop's 2019 is written everywhere; Genre stays listed.", "year-keep-desktops", before_=[yr, gn]),
    ])


def c1e():
    alb = GH + "(12 songs)"
    s0 = st(F(alb, "album", Year="2020"))
    s1 = ch(ch(s0, ["Desktop"], setf("album", Year="2019")), ["Laptop"], setf("album", Year="2018"))
    s2 = ch(s0, "all", setf("album", Year="2018"))
    hist0 = H(("From Laptop: tags of 12 songs", "10:06", False), ("From Desktop: tags of 12 songs", "10:03", False))
    songs = list(R.GLASS) + ["Ninth Wave", "Last Light"]
    per_song = [changed(Y, [("2018", ("Laptop",)), ("2019", ("Desktop",))], song=t, file=f"{i + 1:02} {t}.flac",
                        key=f"Lumen Drift/Glass Harbor/{i:02}") for i, t in enumerate(songs)]
    album = prob("Glass Harbor", "Year changed on two computers · 12 songs",
                 [(V("2018"), ("Laptop",), "all 12 songs"), (V("2019"), ("Desktop",), "all 12 songs")],
                 file="12 songs", key="Lumen Drift/Glass Harbor")
    case("C1e", "One field set two ways on a whole album", [
        before([("Desktop", T0, "Edit tags on Glass Harbor's 12 songs: Year 2019"),
                ("Laptop", T1, "Edit tags on Glass Harbor's 12 songs: Year 2018")], s1, s0,
               say="Desktop and Laptop each set the year of a whole album, 12 songs, in one save each, differently."),
        settled(["Two entries of 12 changes each; Laptop's is the later, so all 12 songs take 2018 everywhere.",
                 "Whether that lists as 12 problems, one a song, or one for the album as the two saves made it, is "
                 "open: the options follow."], hist0, s2, s1,
                say="Every computer ends with 2018 on all 12 songs."),
        listed(per_song, s2, opt="Option A: a row per song", slug="listed-option-a-per-song", step="3 · Listed, Option A",
               say="Option A: twelve rows, one a song, each chosen alone; there is no choice for all."),
        listed([album], s2, opt="Option B: one row for the album", slug="listed-option-b-album",
               step="4 · Listed, Option B",
               say="Option B: one row for the album, as the two saves made it; each value's row says the songs it covers."),
        result(per_song[0], {1}, per_song[1:], H(("Year 2019 for Tidewater, Desktop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("album", Year="2018 (2019 on Tidewater)")), s2, "5 · Option A: one song, Desktop's",
               "Option A: Tidewater takes Desktop's 2019; the other 11 stay listed, the next one selected.",
               "option-a-one-song", before_=per_song),
        result(album, {1}, [], H(("Year 2019 for 12 songs, Desktop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("album", Year="2019")), s2, "6 · Option B: Desktop's",
               "Option B: Desktop's 2019 is written on all 12 songs everywhere, one Change history entry; the row goes.",
               "option-b-desktops"),
        result(album, {0}, [], H(("Kept Laptop's Year for 12 songs", "11:00", True)) + hist0, s2, s2,
               "7 · Option B: Laptop's", "Keeping the value that won changes no file; the row goes.", "option-b-laptops"),
    ])


def c1f():
    s0 = st(F(SH, "A", Rating="4 stars"))
    s1 = ch(ch(s0, ["Desktop"], setf("A", Rating="5 stars")), ["Laptop"], setf("A", Rating="3 stars"))
    s2 = ch(s0, "all", setf("A", Rating="3 stars"))
    hist0 = H(("From Laptop: rating of 1 song", "10:06", False), ("From Desktop: rating of 1 song", "10:03", False))
    P = changed("Rating", [(STARS(3), ("Laptop",)), (STARS(5), ("Desktop",))])
    case("C1f", "A rating set two ways", [
        before([("Desktop", T0, "Rates Small Hours 5 stars"), ("Laptop", T1, "Rates Small Hours 3 stars")], s1, s0,
               say="Desktop and Laptop each rate the same song while apart, differently."),
        settled(["A rating is a field like another (R20.21: \"a rating too\"): the latest, Laptop's 3 stars, stands "
                 "everywhere, in ratings.json and, where ratings are written into files, in the file."], hist0, s2, s1,
                say="Every computer ends with Laptop's 3 stars."),
        listed([P], s2, say="Desktop lists the rating, each value as stars: Laptop's 3, which every computer holds, "
                            "checked; the pin on Desktop's own 5."),
        result(P, {0}, [], H(("Kept Laptop's rating for Small Hours", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: Laptop's 3 stars", "Nothing is written; the problem goes everywhere.", "keep-laptops"),
        result(P, {1}, [], H(("Rating 5 stars for Small Hours, Desktop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("A", Rating="5 stars")), s2, "5 · Choice: Desktop's 5 stars",
               "5 stars is written everywhere; the problem goes.", "keep-desktops"),
    ])


# ------------------------------------------------------------------ C2: two different files at one path
GHL = GH + "01 Glass Harbor (Laptop).flac"
GHM = GH + "01 Glass Harbor (Media-PC).flac"
GHS = GH + "01 Glass Harbor (Studio-PC).flac"
GHD = GH + "01 Glass Harbor (Desktop).flac"
CD_, DL_, VI_ = "5:11 · FLAC · 32.6 MB · CD rip", "5:09 · FLAC · 30.1 MB · download", "5:14 · FLAC · 35.0 MB · vinyl"


def files(rows, words=None, **kw):
    """Files at one path: a checkbox row each, every one checked and pinned, as every computer holds
    them all."""
    n = len(rows)
    return prob("Glass Harbor", words or ("Two files for one song" if n == 2 else f"{n} files for one song"), rows,
                file="01 Glass Harbor.flac", kind="Files", mark="check", now=range(n), **kw)


def c2a():
    a, b = F(GHF, "A", Rip="CD"), F(GHF, "B", Rip="download")
    s0 = st()
    s1 = ch(ch(s0, ["Desktop"], add(a)), ["Laptop"], add(b))
    bl = F(GHL, "B", Rip="download")
    s2 = st(a, bl)
    P = files([(FILE("01 Glass Harbor.flac", CD_), ("Desktop",)), (FILE("01 Glass Harbor (Laptop).flac", DL_), ("Laptop",))])
    hist0 = H(("From Desktop: 1 song added", "10:03", False), ("From Laptop: 1 song added", "10:06", False))
    keep_d = ch(s2, "all", tr("B"))
    keep_l_plain = ch(ch(s2, "all", tr("A")), "all", mv("B", GHF))
    keep_l_stay = ch(s2, "all", tr("A"))
    case("C2a", "Two computers add different files at one path", [
        before([("Desktop", T0, "Adds 01 Glass Harbor.flac, ripped from the CD"),
                ("Laptop", T1, "Adds 01 Glass Harbor.flac, a download")], s1, s0,
               say="Desktop and Laptop each add a different file under the same name in the same folder."),
        settled(["Different whole hashes at one path: both are kept. The later, Laptop's, is renamed by its "
                 "computer's name, \"01 Glass Harbor (Laptop).flac\", on every computer, Laptop too.",
                 "Each computer then holds both files."], hist0, s2, s1,
                say="Every computer holds both files: Desktop's under the name, Laptop's renamed \"(Laptop)\"."),
        listed([P], s2, say="A checkbox per file, both checked as every computer holds both; the pin marks the file "
                            "Laptop added. A file left unchecked goes to every computer's trash; Apply needs one checked."),
        result(P, {0}, [], H(("Kept Desktop's 01 Glass Harbor.flac", "11:00", True)) + hist0, keep_d, s2,
               "4 · Choice: Desktop's only", "Laptop's file, unchecked, goes to the trash on every computer, each its "
               "own trash; Desktop's stays.", "keep-desktops"),
        result(P, {1}, [], H(("Kept Laptop's 01 Glass Harbor.flac", "11:00", True)) + hist0, keep_l_plain, s2,
               "5 · Choice: Laptop's only, Option A", "Option A: Desktop's file goes to every trash, and Laptop's takes "
               "the plain name back, everywhere.", "keep-laptops-option-a-plain-name"),
        result(P, {1}, [], H(("Kept Laptop's 01 Glass Harbor (Laptop).flac", "11:00", True)) + hist0, keep_l_stay, s2,
               "6 · Choice: Laptop's only, Option B", "Option B: Desktop's file goes to every trash, and Laptop's keeps "
               "its \"(Laptop)\" name: R20 doesn't say it is renamed back.", "keep-laptops-option-b-stays"),
        result(P, {0, 1}, [], H(("Kept both files of Glass Harbor", "11:00", True)) + hist0, s2, s2,
               "7 · Choice: both", "Apply with both checked: both stay as they are on every computer; the problem goes.",
               "keep-both"),
    ])


def c2b():
    a, b, c = F(GHF, "A", Rip="CD"), F(GHF, "B", Rip="download"), F(GHF, "C", Rip="vinyl")
    s0 = st()
    s1 = ch(ch(ch(s0, ["Desktop"], add(a)), ["Laptop"], add(b)), ["Media-PC"], add(c))
    s2 = st(a, F(GHL, "B", Rip="download"), F(GHM, "C", Rip="vinyl"))
    hist0 = H(("From Media-PC: 1 song added", "10:08", False), ("From Laptop: 1 song added", "10:06", False),
              ("From Desktop: 1 song added", "10:03", False))
    P = files([(FILE("01 Glass Harbor.flac", CD_), ("Desktop",)), (FILE("01 Glass Harbor (Laptop).flac", DL_), ("Laptop",)),
               (FILE("01 Glass Harbor (Media-PC).flac", VI_), ("Media-PC",))], latest=("Media-PC", "Laptop", "Desktop"))
    case("C2b", "Three computers add three different files at one path", [
        before([("Desktop", T0, "Adds 01 Glass Harbor.flac (CD)"), ("Laptop", T1, "Adds 01 Glass Harbor.flac (download)"),
                ("Media-PC", T2, "Adds 01 Glass Harbor.flac (vinyl)")], s1, s0,
               say="Three computers each add a different file under one name, apart."),
        settled(["Taken two at a time, the later of each pair is renamed: Laptop's (Laptop), Media-PC's "
                 "(Media-PC); Desktop's, the earliest, keeps the name. Every order of applying gives this.",
                 "All three files are on every computer, and they are one problem: three files for one song."],
                hist0, s2, s1,
                say="Every computer holds the three files, the two later ones renamed by their computers' names."),
        listed([P], s2, say="One problem with three checkbox rows: check the files to keep; the rest go to every trash."),
        result(P, {0}, [], H(("Kept Desktop's 01 Glass Harbor.flac", "11:00", True)) + hist0,
               ch(s2, "all", tr("B"), tr("C")), s2, "4 · Choice: Desktop's only",
               "The other two go to the trash on every computer.", "keep-desktops"),
        result(P, {1}, [], H(("Kept Laptop's 01 Glass Harbor.flac", "11:00", True)) + hist0,
               ch(s2, "all", tr("A"), tr("C"), mv("B", GHF)), s2, "5 · Choice: Laptop's only",
               "Desktop's and Media-PC's go to every trash; Laptop's takes the plain name (C2a's Option A for the name).",
               "keep-laptops"),
        result(P, {2}, [], H(("Kept Media-PC's 01 Glass Harbor.flac", "11:00", True)) + hist0,
               ch(s2, "all", tr("A"), tr("B"), mv("C", GHF)), s2, "6 · Choice: Media-PC's only",
               "The other two go to every trash; Media-PC's takes the plain name.", "keep-media-pcs"),
        result(P, {1, 2}, [], H(("Kept Laptop's and Media-PC's 01 Glass Harbor.flac", "11:00", True)) + hist0,
               ch(s2, "all", tr("A"), mv("B", GHF)), s2, "7 · Choice: Laptop's and Media-PC's",
               "Desktop's goes to every trash; Laptop's, the earliest added of the two kept, takes the plain name, and "
               "Media-PC's keeps \"(Media-PC)\".", "keep-laptops-and-media-pcs"),
        result(P, {0, 1, 2}, [], H(("Kept all three files of Glass Harbor", "11:00", True)) + hist0, s2, s2,
               "8 · Choice: all three", "All three stay; the problem goes.", "keep-all"),
    ])


def c2c():
    a, b, c = F(GHF, "A", Rip="CD"), F(GHF, "B", Rip="download"), F(GHF, "C", Rip="vinyl")
    s0 = st()
    s1 = ch(ch(ch(ch(s0, ["Desktop"], add(a)), ["Media-PC"], add(a)), ["Laptop"], add(b)), ["Studio-PC"], add(c))
    sa = st(a, F(GHL, "B", Rip="download"), F(GHS, "C", Rip="vinyl"))
    sb = st(c, F(GHL, "B", Rip="download"), F(GHM, "A", Rip="CD"))
    hist0 = H(("From Laptop: 1 song added", "10:06", False), ("From Media-PC: 1 song added", "10:05", False),
              ("From Desktop: 1 song added", "10:03", False))
    one_a = files([(FILE("01 Glass Harbor.flac", CD_), ("Desktop", "Media-PC")),
                   (FILE("01 Glass Harbor (Laptop).flac", DL_), ("Laptop",)),
                   (FILE("01 Glass Harbor (Studio-PC).flac", VI_), ("Studio-PC",))],
                  latest=("Laptop", "Media-PC", "Studio-PC", "Desktop"))
    one_b = files([(FILE("01 Glass Harbor.flac", VI_), ("Studio-PC",)),
                   (FILE("01 Glass Harbor (Laptop).flac", DL_), ("Laptop",)),
                   (FILE("01 Glass Harbor (Media-PC).flac", CD_), ("Desktop", "Media-PC"))],
                  latest=("Laptop", "Media-PC", "Studio-PC", "Desktop"))
    case("C2c", "Four computers: two add the same file, two different ones", [
        before([("Desktop", T0, "Adds 01 Glass Harbor.flac (CD)"), ("Studio-PC", T3, "Adds 01 Glass Harbor.flac (vinyl)"),
                ("Media-PC", T4, "Adds 01 Glass Harbor.flac (the same CD rip, byte for byte)"),
                ("Laptop", T1, "Adds 01 Glass Harbor.flac (download)")], s1, s0,
               say="Desktop and Media-PC add the identical file; Laptop and Studio-PC each add a different one, all apart."),
        settled(["Desktop's and Media-PC's files are one file (one whole hash): no conflict between them.",
                 "Against Studio-PC's (10:03), the identical file is the earlier as Desktop added it (10:02) and the "
                 "later as Media-PC did (10:04). Option A: the earliest of identical adds counts, so the CD rip keeps "
                 "the name; Studio-PC's and Laptop's are renamed."], hist0, sa, s1, slug="settled-option-a-earliest",
                step="2 · Settled, Option A", say="Option A: the identical file counts from its earliest add and keeps "
                "the name; the other two are renamed."),
        settled(["Option B: the latest of identical adds counts (10:04), so Studio-PC's vinyl rip (10:03) is the "
                 "earlier and keeps the name; the CD rip is renamed, by Media-PC's name, the later adder's.",
                 "Laptop's, the latest of all, is renamed (Laptop) either way."], hist0, sb, s1,
                slug="settled-option-b-latest", step="3 · Settled, Option B",
                say="Option B: the identical file counts from its latest add, so it is renamed \"(Media-PC)\"."),
        listed([one_a], sa, opt="Option A", slug="listed-option-a", step="4 · Listed, Option A",
               say="Option A: three files, the CD rip one row with the pills of both computers that added it."),
        listed([one_b], sb, opt="Option B", slug="listed-option-b", step="5 · Listed, Option B",
               say="Option B: the same three files, but the vinyl rip under the plain name."),
        result(one_a, {0}, [], H(("Kept the CD rip of Glass Harbor", "11:00", True)) + hist0,
               ch(sa, "all", tr("B"), tr("C")), sa, "6 · Option A: the CD rip only",
               "The CD rip stays under the name; Laptop's and Studio-PC's go to every trash.", "option-a-keep-desktops"),
        result(one_a, {2}, [], H(("Kept Studio-PC's 01 Glass Harbor.flac", "11:00", True)) + hist0,
               ch(sa, "all", tr("A"), tr("B"), mv("C", GHF)), sa, "7 · Option A: Studio-PC's only",
               "The CD rip and Laptop's go to every trash; Studio-PC's takes the plain name.", "option-a-keep-studio-pcs"),
        result(one_a, {0, 1, 2}, [], H(("Kept all three files of Glass Harbor", "11:00", True)) + hist0, sa, sa,
               "8 · Option A: all three", "All three stay; the problem goes.", "option-a-keep-all"),
        result(one_b, {2}, [], H(("Kept the CD rip of Glass Harbor", "11:00", True)) + hist0,
               ch(sb, "all", tr("B"), tr("C"), mv("A", GHF)), sb, "9 · Option B: the CD rip only",
               "Option B: keeping the CD rip moves it back to the plain name; the other two go to every trash.",
               "option-b-keep-media-pcs"),
    ])


def c2d():
    a, b = F(GHF, "A", Rip="CD", Year="2019"), F(GHF, "B", Rip="download", Year="2019")
    s0 = st()
    s1 = ch(ch(s0, ["Desktop"], add(a)), ["Laptop"], add(b))
    bl = F(GHL, "B", Rip="download", Year="2019")
    s2 = st(a, bl)
    s3 = ch(s2, ["Media-PC"], setf("B", Year="2021"))
    s4 = ch(s2, "all", setf("B", Year="2021"))
    hist0 = H(("From Media-PC: tags of 1 song", "10:31", False), ("From Laptop: 1 song added", "10:06", False),
              ("From Desktop: 1 song added", "10:03", False))
    plain = files([(FILE("01 Glass Harbor.flac", CD_), ("Desktop",)), (FILE("01 Glass Harbor (Laptop).flac", DL_), ("Laptop",))])
    named = files([(FILE("01 Glass Harbor.flac", CD_), ("Desktop",)),
                   (FILE("01 Glass Harbor (Laptop).flac", DL_), ("Laptop",), "Year 2021, set on Media-PC")])
    seen = ch(s4, "all", tr("B"))
    # chosen before the edit reached Laptop: Laptop, and here Desktop and Studio-PC, trash Laptop's file as they
    # had it (2019) and get it back with Media-PC's edit; Media-PC, which made the edit, never trashes it
    unseen_s = ch(s3, ["Desktop", "Laptop", "Studio-PC"], tr("B"), add(F(GHL, "B", Rip="download", Year="2021")))
    back = prob("Glass Harbor", "Moved to trash on Laptop, edited on Media-PC",
                [(V("Year 2021"), ("Media-PC",)), (TRASH, ("Laptop",))], file="01 Glass Harbor (Laptop).flac",
                kind="Trash")
    case("C2d", "Two files at one path, then one edited on a third computer", [
        before([("Desktop", T0, "Adds 01 Glass Harbor.flac (CD)"), ("Laptop", T1, "Adds 01 Glass Harbor.flac (download)")],
               s1, s0, say="C2a's start: two different files under one name."),
        settled(["As C2a: both kept, Laptop's renamed (Laptop) everywhere, and listed."], hist0[1:], s2, s1,
                say="Every computer holds both files; the problem waits for a choice."),
        event([("Media-PC", "10:30", "Edit tags on 01 Glass Harbor (Laptop).flac: Year 2021")], s3, s2,
              "3 · Then: Media-PC edits Laptop's file", "Before anyone chooses, Media-PC fixes the year of Laptop's file.",
              "media-pc-edits"),
        listed([named], s4, slug="listed", step="4 · Listed",
               say="The edit reaches every computer; the panel shows Laptop's file with Media-PC's year under it."),
        result(named, {0}, [], H(("Kept Desktop's 01 Glass Harbor.flac", "11:00", True)) + hist0, seen, s4,
               "5 · Choice: Desktop's only, the edit seen", "Laptop had the edit when it chose, so the trash comes "
               "after it: Laptop's file, edit and all, goes to every trash.", "keep-desktops-edit-seen"),
        result(plain, {0}, [back], H(("From Media-PC: tags of 1 song", "11:02", False),
                                     ("Kept Desktop's 01 Glass Harbor.flac", "11:00", True)) + hist0[1:],
               unseen_s, s3, "6 · Choice: Desktop's only, the edit not yet seen",
               "Had Laptop chosen before the edit reached it, its trash and the edit would be made apart: the edit "
               "wins (C4): the file comes back with it, each trash keeping its copy, and a new problem asks.",
               "keep-desktops-edit-unseen", after_sel=back, before_=[plain]),
        result(named, {1}, [], H(("Kept Laptop's 01 Glass Harbor.flac", "11:00", True)) + hist0,
               ch(s4, "all", tr("A"), mv("B", GHF)), s4, "7 · Choice: Laptop's only",
               "Desktop's file goes to every trash; Laptop's, with Media-PC's 2021, takes the plain name (C2a's Option A).",
               "keep-laptops"),
        result(named, {0, 1}, [], H(("Kept both files of Glass Harbor", "11:00", True)) + hist0, s4, s4,
               "8 · Choice: both", "Both stay, the edit with Laptop's file.", "keep-both"),
    ])


# ------------------------------------------------------------------ C3: moved or renamed two ways
def places(rows, **kw):
    n = len({c for r in rows for c in r[1]})
    return prob("Small Hours", "Moved on two computers" if n == 2 else f"Moved on {n} computers",
                [(PLACE(r[0]),) + tuple(r[1:]) for r in rows], kind="Moved", **kw)


def c3a():
    s0 = st(F(SH, "A"))
    s1 = ch(ch(s0, ["Desktop"], mv("A", SINGLES)), ["Laptop"], mv("A", GH19))
    s2 = ch(s0, "all", mv("A", GH19))
    hist0 = H(("From Laptop: 1 song moved", "10:06", False), ("From Desktop: 1 song moved", "10:03", False))
    P = places([("Lumen Drift/Glass Harbor (2019)/", ("Laptop",)), ("Lumen Drift/Singles/", ("Desktop",))])
    case("C3a", "Moved two ways on two computers", [
        before([("Desktop", T0, "Moves Small Hours to Lumen Drift/Singles/"),
                ("Laptop", T1, "Moves Small Hours to Lumen Drift/Glass Harbor (2019)/")], s1, s0,
               say="Desktop and Laptop each move the same song to a different folder, apart."),
        settled(["Moved two ways: the latest move, Laptop's, stands everywhere; Desktop moves its file again, from "
                 "Singles to Laptop's folder."], hist0, s2, s1,
                say="Every computer ends with the song in Laptop's folder."),
        listed([P], s2, say="Desktop lists both places, each a folder path drawn as a link; the pin marks Singles, "
                            "where Desktop moved it, the check Laptop's place, where the song is."),
        result(P, {0}, [], H(("Kept Laptop's place for Small Hours", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: Laptop's place", "Nothing moves; the problem goes.", "keep-laptops"),
        result(P, {1}, [], H(("Moved Small Hours to Desktop's place", "11:00", True)) + hist0,
               ch(s2, "all", mv("A", SINGLES)), s2, "5 · Choice: Desktop's place",
               "The song moves to Singles on every computer.", "keep-desktops"),
    ])


def c3b():
    s0 = st(F(SH, "A"))
    s1 = ch(ch(ch(s0, ["Desktop"], mv("A", SINGLES)), ["Laptop"], mv("A", GH19)), ["Media-PC"], mv("A", FAV))
    s2 = ch(s0, "all", mv("A", FAV))
    hist0 = H(("From Media-PC: 1 song moved", "10:08", False), ("From Laptop: 1 song moved", "10:06", False),
              ("From Desktop: 1 song moved", "10:03", False))
    P = places([("Favourites/", ("Media-PC",)), ("Lumen Drift/Singles/", ("Desktop",)),
                ("Lumen Drift/Glass Harbor (2019)/", ("Laptop",))])
    case("C3b", "Moved three ways on three computers", [
        before([("Desktop", T0, "Moves Small Hours to Lumen Drift/Singles/"),
                ("Laptop", T1, "Moves it to Lumen Drift/Glass Harbor (2019)/"), ("Media-PC", T2, "Moves it to Favourites/")],
               s1, s0, say="Three computers move the same song to three places, apart."),
        settled(["The latest move, Media-PC's, stands on every computer, whatever order the moves arrive in.",
                 "Needs attention lists one problem with the three places."], hist0, s2, s1,
                say="Every computer ends with the song in Favourites."),
        listed([P], s2, say="One problem with the three places and whose each is."),
        result(P, {0}, [], H(("Kept Media-PC's place for Small Hours", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: Media-PC's place", "Nothing moves; the problem goes.", "keep-media-pcs"),
        result(P, {1}, [], H(("Moved Small Hours to Desktop's place", "11:00", True)) + hist0,
               ch(s2, "all", mv("A", SINGLES)), s2, "5 · Choice: Desktop's place", "The song moves to Singles everywhere.",
               "keep-desktops"),
        result(P, {2}, [], H(("Moved Small Hours to Laptop's place", "11:00", True)) + hist0,
               ch(s2, "all", mv("A", GH19)), s2, "6 · Choice: Laptop's place",
               "The song moves to Glass Harbor (2019) everywhere.", "keep-laptops"),
    ])


def c3c():
    sm = F(SH, "A")
    s0 = st(sm)
    other = F(SINGLES, "B", Rip="single edit")
    s1 = ch(ch(s0, ["Desktop"], mv("A", SINGLES)), ["Laptop"], add(other))
    sing_l = "Lumen Drift/Singles/Small Hours (Laptop).flac"
    sing_d = "Lumen Drift/Singles/Small Hours (Desktop).flac"
    sa = st(F(SINGLES, "A"), F(sing_l, "B", Rip="single edit"))
    sb = st(F(sing_d, "A"), F(SINGLES, "B", Rip="single edit"))
    sc = st(F(SH, "A"), F(SINGLES, "B", Rip="single edit"))
    hist0 = H(("From Laptop: 1 song added", "10:06", False), ("From Desktop: 1 song moved", "10:03", False))
    alb_, sgl_ = "3:47 · FLAC · 27.9 MB · album version", "3:21 · FLAC · 24.6 MB · single edit"

    def two(d_name, l_name):
        return prob("Small Hours", "Two files for one song",
                    [(FILE(d_name, alb_), ("Desktop",), "moved here from Glass Harbor/"),
                     (FILE(l_name, sgl_), ("Laptop",), "added here")],
                    file="Lumen Drift/Singles/", kind="Files", mark="check", now=(0, 1))
    la = two("Small Hours.flac", "Small Hours (Laptop).flac")
    lb = two("Small Hours (Desktop).flac", "Small Hours.flac")
    lc = prob("Small Hours", "Couldn't move: the name is taken",
              [(PLACE("Lumen Drift/Glass Harbor/"), (), "where it was"),
               (PLACE("Lumen Drift/Singles/"), ("Desktop",), "as Small Hours (Desktop).flac")], kind="Moved")
    case("C3c", "Moved on one, while another adds a different file at the destination", [
        before([("Desktop", T0, "Moves Small Hours to Lumen Drift/Singles/Small Hours.flac"),
                ("Laptop", T1, "Adds a single edit as Lumen Drift/Singles/Small Hours.flac")], s1, s0,
               say="Desktop moves the album version into Singles while Laptop adds the single edit under that very name."),
        settled(["R20.21's two-files rule speaks of two files added or replaced at one path; a move landing on a new "
                 "file isn't named. Option A: treat it as two files at one path: the later, Laptop's, is renamed."],
                hist0, sa, s1, slug="settled-option-a-later-renamed", step="2 · Settled, Option A",
                say="Option A: both files in Singles, Laptop's (the later) renamed \"(Laptop)\"."),
        settled(["Option B: the file already added keeps its name, and the move lands under a renamed name, "
                 "\"(Desktop)\", whatever the times."], hist0, sb, s1, slug="settled-option-b-move-renamed",
                step="3 · Settled, Option B", say="Option B: Laptop's file keeps the name; Desktop's moved song is renamed."),
        settled(["Option C: a move onto a name that is taken isn't made: the song goes back to where it was, "
                 "everywhere, and Laptop's file keeps the name."], hist0, sc, s1, slug="settled-option-c-move-undone",
                step="4 · Settled, Option C", say="Option C: Desktop's move is undone everywhere; a problem says why."),
        listed([la], sa, opt="Option A", slug="listed-option-a", step="5 · Listed, Option A",
               say="Option A: one problem, two files for one song; not a move problem too, as only Desktop moved it."),
        listed([lb], sb, opt="Option B", slug="listed-option-b", step="6 · Listed, Option B",
               say="Option B: the same one problem, the moved file renamed."),
        listed([lc], sc, opt="Option C", slug="listed-option-c", step="7 · Listed, Option C",
               say="Option C: one problem of a new kind, a move that couldn't be made: where it was, or the move "
                   "under a new name."),
        result(la, {0}, [], H(("Kept Desktop's Singles/Small Hours.flac", "11:00", True)) + hist0,
               ch(sa, "all", tr("B")), sa, "8 · Option A: Desktop's only",
               "Laptop's single edit goes to every trash; the moved song stays in Singles.", "option-a-keep-desktops"),
        result(la, {1}, [], H(("Kept Laptop's Singles/Small Hours.flac", "11:00", True)) + hist0,
               ch(sa, "all", tr("A"), mv("B", SINGLES)), sa, "9 · Option A: Laptop's only",
               "The album version goes to every trash (it is gone from the album too); the single takes the name.",
               "option-a-keep-laptops"),
        result(la, {0, 1}, [], H(("Kept both files of Small Hours", "11:00", True)) + hist0, sa, sa,
               "10 · Option A: both", "Both stay in Singles; the problem goes.", "option-a-keep-both"),
    ])


# ------------------------------------------------------------------ C4: moved to the trash on one, changed on another
def trashed(words, rows, **kw):
    return prob("Small Hours", words, rows, kind="Trash", **kw)


def c4a():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(s0, ["Desktop"], tr("A")), ["Laptop"], setf("A", Year="2018"))
    s2 = ch(s0, ["Laptop", "Media-PC", "Studio-PC"], setf("A", Year="2018"))
    s2 = ch(s2, ["Desktop"], tr("A"), add(F(SH, "A", Year="2018")))
    hist0 = H(("From Laptop: tags of 1 song", "10:06", False), ("From Desktop: 1 song to the trash", "10:03", False))
    P = trashed("Moved to trash on Desktop, edited on Laptop", [(V("Year 2018"), ("Laptop",)), (TRASH, ("Desktop",))])
    s_tr = ch(s2, "all", tr("A", SH))
    case("C4a", "Moved to the trash on one, edited on another", [
        before([("Desktop", T0, "Move to trash: Small Hours"), ("Laptop", T1, "Edit tags: Year 2020 → 2018")], s1, s0,
               say="Desktop moves Small Hours to its trash while Laptop fixes its year, apart."),
        settled(["The change wins over the trash, whatever the times: the song stays, with 2018, and goes back to "
                 "Desktop, which receives it again (Principle 5).", "Desktop's own trash keeps the copy it threw away."],
                hist0, s2, s1, say="The song stays everywhere with Laptop's year; Desktop gets it back, and its trash keeps "
                "the old copy."),
        listed([P], s2, say="Desktop lists one problem: the edit, which every computer holds, checked; or Moved to "
                            "trash, pinned as Desktop's own choice."),
        result(P, {0}, [], H(("Kept Small Hours, deleted on Desktop", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: the edit", "The song stays with the edit; the problem goes.", "keep"),
        result(P, {1}, [], H(("Small Hours to the trash, every computer", "11:00", True)) + hist0, s_tr, s2,
               "5 · Choice: Moved to trash", "Each computer moves the song, edit and all, to its own trash; "
               "Desktop's trash then holds both copies.", "move-to-trash"),
    ])


def c4b():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(ch(s0, ["Desktop"], tr("A")), ["Laptop"], setf("A", Year="2018")), ["Media-PC"], setf("A", Year="2017"))
    s2 = ch(s0, ["Laptop", "Media-PC", "Studio-PC"], setf("A", Year="2017"))
    s2 = ch(s2, ["Desktop"], tr("A"), add(F(SH, "A", Year="2017")))
    hist0 = H(("From Media-PC: tags of 1 song", "10:08", False), ("From Laptop: tags of 1 song", "10:06", False),
              ("From Desktop: 1 song to the trash", "10:03", False))
    P = trashed("Moved to trash on Desktop, edited on 2 computers",
                [(V("Year 2017"), ("Media-PC",)), (V("Year 2018"), ("Laptop",)), (TRASH, ("Desktop",))])
    case("C4b", "Trash on one, conflicting edits on two others", [
        before([("Desktop", T0, "Move to trash: Small Hours"), ("Laptop", T1, "Edit tags: Year 2018"),
                ("Media-PC", T2, "Edit tags: Year 2017")], s1, s0,
               say="Desktop trashes the song while Laptop and Media-PC set its year differently, all apart."),
        settled(["Each edit wins over the trash; between the edits the latest, Media-PC's 2017, stands. The song goes "
                 "back to Desktop with 2017; Desktop's trash keeps its old copy.", "Needs attention lists one problem "
                 "for the song: both edits and the trash."], hist0, s2, s1,
                say="The song stays everywhere with Media-PC's 2017; Desktop gets it back."),
        listed([P], s2, say="One problem with the trash and both edits, a row each."),
        result(P, {0}, [], H(("Kept Small Hours with Media-PC's Year", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: Media-PC's edit", "Nothing is written; the problem goes.", "keep-media-pcs"),
        result(P, {1}, [], H(("Year 2018 for Small Hours, Laptop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("A", SH, Year="2018")), s2, "5 · Choice: Laptop's edit",
               "2018 is written everywhere; the song stays.", "keep-laptops"),
        result(P, {2}, [], H(("Small Hours to the trash, every computer", "11:00", True)) + hist0,
               ch(s2, "all", tr("A", SH)), s2, "6 · Choice: Moved to trash",
               "The song goes to every computer's trash, as Desktop first wanted.", "move-to-trash"),
    ])


def c4c():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(ch(s0, ["Desktop"], tr("A")), ["Media-PC"], tr("A")), ["Laptop"], setf("A", Year="2018"))
    s2 = ch(s0, ["Laptop", "Studio-PC"], setf("A", Year="2018"))
    s2 = ch(s2, ["Desktop", "Media-PC"], tr("A"), add(F(SH, "A", Year="2018")))
    hist0 = H(("From Laptop: tags of 1 song", "10:06", False), ("From Media-PC: 1 song to the trash", "10:05", False),
              ("From Desktop: 1 song to the trash", "10:03", False))
    P = trashed("Moved to trash on 2 computers, edited on Laptop",
                [(V("Year 2018"), ("Laptop",)), (TRASH, ("Desktop", "Media-PC"))])
    case("C4c", "Trash on two computers, an edit on a third", [
        before([("Desktop", T0, "Move to trash: Small Hours"), ("Media-PC", T4, "Move to trash: Small Hours"),
                ("Laptop", T1, "Edit tags: Year 2018")], s1, s0,
               say="Desktop and Media-PC both trash the song while Laptop edits it, apart."),
        settled(["The edit wins over each trash: the song stays with 2018 and goes back to both Desktop and Media-PC; "
                 "each trash keeps the copy thrown away."], hist0, s2, s1,
                say="The song stays everywhere; both computers that trashed it get it back."),
        listed([P], s2, say="One problem; Moved to trash is one row with the pills of both computers that trashed it."),
        result(P, {0}, [], H(("Kept Small Hours, deleted on 2 computers", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: the edit", "The song stays; the problem goes.", "keep"),
        result(P, {1}, [], H(("Small Hours to the trash, every computer", "11:00", True)) + hist0,
               ch(s2, "all", tr("A", SH)), s2, "5 · Choice: Moved to trash",
               "Every computer's trash gets the song; Desktop's and Media-PC's then hold two copies each.",
               "move-to-trash"),
    ])


def c4d():
    s0 = st(F(SH, "A"))
    s1 = ch(ch(s0, ["Desktop"], tr("A")), ["Laptop"], mv("A", SINGLES))
    s2 = ch(s0, ["Laptop", "Media-PC", "Studio-PC"], mv("A", SINGLES))
    s2 = ch(s2, ["Desktop"], tr("A"), add(F(SINGLES, "A")))
    hist0 = H(("From Laptop: 1 song moved", "10:06", False), ("From Desktop: 1 song to the trash", "10:03", False))
    P = trashed("Moved to trash on Desktop, moved on Laptop",
                [(PLACE("Lumen Drift/Singles/"), ("Laptop",)), (TRASH, ("Desktop",))], file="Small Hours.flac")
    case("C4d", "Moved to the trash on one, moved on another", [
        before([("Desktop", T0, "Move to trash: Small Hours"), ("Laptop", T1, "Moves Small Hours to Lumen Drift/Singles/")],
               s1, s0, say="Desktop trashes the song while Laptop moves it."),
        settled(["A move is a change of the song, so it wins over the trash: the song stays, in Singles, and goes back "
                 "to Desktop there; Desktop's trash keeps its copy."], hist0, s2, s1,
                say="The song stays everywhere in Laptop's new place."),
        listed([P], s2, say="The row's words say \"moved\" where R20's heading said \"edited\"; the panel shows the "
                            "new place, or Moved to trash."),
        result(P, {0}, [], H(("Kept Small Hours, deleted on Desktop", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: Laptop's place", "The song stays in Singles; the problem goes.", "keep"),
        result(P, {1}, [], H(("Small Hours to the trash, every computer", "11:00", True)) + hist0,
               ch(s2, "all", tr("A", SINGLES)), s2, "5 · Choice: Moved to trash",
               "Every computer's trash gets the song from Singles.", "move-to-trash"),
    ])


def c4e():
    s0 = st(F(SH, "A", Rip="MP3 rip"))
    new = F(SH, "B", Rip="FLAC rip")
    s1 = ch(s0, ["Desktop"], tr("A"))
    s1 = ch(s1, ["Laptop"], tr("A"), add(new))
    s2 = ch(s0, ["Media-PC", "Studio-PC"], tr("A"), add(new))
    s2["Laptop"], s2["Desktop"] = copy.deepcopy(s1["Laptop"]), copy.deepcopy(s1["Desktop"])
    s2 = ch(s2, ["Desktop"], add(new))
    hist0 = H(("From Laptop: 1 song replaced", "10:06", False), ("From Desktop: 1 song to the trash", "10:03", False))
    P = trashed("Moved to trash on Desktop, replaced on Laptop",
                [(FILE("03 Small Hours.flac", "3:47 · FLAC · 27.9 MB · FLAC rip"), ("Laptop",)), (TRASH, ("Desktop",))])
    case("C4e", "Moved to the trash on one, its audio replaced on another", [
        before([("Desktop", T0, "Move to trash: Small Hours"), ("Laptop", T1, "Replaces Small Hours with a better rip")],
               s1, s0, say="Desktop trashes the song while Laptop replaces its audio with a better rip, which puts the "
               "old file in Laptop's trash."),
        settled(["The replacement is a change and wins over the trash: the new file goes to every computer, Desktop "
                 "too; each other computer moves its old file to its trash (R20.15)."], hist0, s2, s1,
                say="Every computer ends with the FLAC rip; every trash has the old MP3."),
        listed([P], s2, say="Desktop lists it: the new file, drawn as a file with its ▶, checked, or Moved to trash, "
                            "Desktop's own choice, pinned."),
        result(P, {0}, [], H(("Kept Small Hours, deleted on Desktop", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: the new file", "The FLAC rip stays; the problem goes.", "keep"),
        result(P, {1}, [], H(("Small Hours to the trash, every computer", "11:00", True)) + hist0,
               ch(s2, "all", tr("B")), s2, "5 · Choice: Moved to trash",
               "The FLAC rip goes to every trash too; each trash then holds both rips.", "move-to-trash"),
    ])


# ------------------------------------------------------------------ C5: combinations and timing
def c5a():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(s0, ["Desktop"], setf("A", Year="2019"), mv("A", SINGLES)), ["Laptop"], setf("A", Year="2018"),
            mv("A", GH19))
    s2 = ch(s0, "all", setf("A", Year="2018"), mv("A", GH19))
    hist0 = H(("From Laptop: tags of 1 song, 1 moved", "10:07", False), ("From Desktop: tags of 1 song, 1 moved", "10:04", False))
    vals = [("2018", ("Laptop",)), ("2019", ("Desktop",))]
    where = [("Lumen Drift/Glass Harbor (2019)/", ("Laptop",)), ("Lumen Drift/Singles/", ("Desktop",))]
    yr = changed(Y, vals, also=("Moved on two computers",))
    pl = places(where, also=("Year changed on two computers",))
    yr2, pl2 = changed(Y, vals), places(where)
    sy = ch(s2, "all", setf("A", Year="2019"))
    sp = ch(s2, "all", mv("A", SINGLES))
    sboth = ch(sy, "all", mv("A", SINGLES))
    case("C5a", "One song changed and moved two ways at once", [
        before([("Desktop", T0, "Edit tags: Year 2019"), ("Desktop", T3, "Moves Small Hours to Lumen Drift/Singles/"),
                ("Laptop", T1, "Edit tags: Year 2018"), ("Laptop", "10:06", "Moves it to Glass Harbor (2019)/")], s1, s0,
               say="Desktop and Laptop each change the year and move the song, differently."),
        settled(["Two conflicts, each settled on its own: Laptop's year and Laptop's place, both the later."], hist0,
                s2, s1, say="Every computer ends with Laptop's year, in Laptop's folder."),
        listed([yr, pl], s2, say="Two rows for one song, each panel linking the other under Also; each is chosen "
                                 "apart, in either order."),
        result(yr, {1}, [pl2], H(("Year 2019 for Small Hours, Desktop's", "11:00", True)) + hist0, sy, s2,
               "4 · Order 1: the year first", "Desktop's 2019 is written everywhere; the place stays listed, selected "
               "next.", "order-1-year-first", before_=[yr, pl]),
        result(pl2, {1}, [], H(("Moved Small Hours to Desktop's place", "11:01", True),
                               ("Year 2019 for Small Hours, Desktop's", "11:00", False)) + hist0, sboth, sy,
               "5 · Order 1: then the place", "The song moves to Singles everywhere; nothing of it is left to settle.",
               "order-1-then-place"),
        result(pl, {1}, [yr2], H(("Moved Small Hours to Desktop's place", "11:00", True)) + hist0, sp, s2,
               "6 · Order 2: the place first", "The song moves to Singles everywhere; the year stays listed.",
               "order-2-place-first", before_=[yr, pl], after_sel=yr2),
        result(yr2, {1}, [], H(("Year 2019 for Small Hours, Desktop's", "11:01", True),
                               ("Moved Small Hours to Desktop's place", "11:00", False)) + hist0, sboth, sp,
               "7 · Order 2: then the year", "The same end as Order 1: 2019, in Singles.", "order-2-then-year"),
    ])


def c5b():
    s0 = st(F(SH, "A", Year="2018"))
    first = changed(Y, [("2018", ("Laptop",)), ("2019", ("Desktop",))])
    s_apart = ch(s0, ["Laptop"], off())
    s1 = ch(s_apart, ["Desktop", "Media-PC", "Studio-PC"], setf("A", Year="2019"))
    s2 = ch(s1, ["Laptop"], setf("A", Year="2018"))
    s3 = ch(s2, "all", off(False), setf("A", Year="2018"))
    again = changed(Y, [("2018", ("Laptop",)), ("2019", ("Desktop",))])
    hist1 = H(("Year 2019 for Small Hours, Desktop's", "11:00", False), ("From Laptop: tags of 1 song", "10:06", False))
    case("C5b", "One problem settled two ways on two computers while apart", [
        listed([first], s_apart, step="1 · Before: listed",
               say="C1a's problem (Laptop's 2018 won, Desktop's 2019 listed) is on every computer; Laptop is away "
               "from the others."),
        result(first, {1}, [], hist1, s1, s_apart, "2 · Apart: Desktop chooses its own",
               "Desktop chooses its own 2019; Media-PC and Studio-PC get it; Laptop, away, doesn't.",
               "desktop-chooses-its-own"),
        result(first, {0}, [], H(("Kept Laptop's Year for Small Hours", "11:03", True),
                                 ("From Laptop: tags of 1 song", "10:06", False)),
               s2, s1, "3 · Apart: Laptop keeps its own", "Laptop, still away, applies its own 2018 at 11:03: pin and "
               "check on one row, as it holds its own value.", "laptop-keeps-its-own", screen="Laptop"),
        settled(["The two choices were made apart: two changes of Year. The latest, Laptop's (11:03), stands: 2018 "
                 "everywhere, and Desktop, Media-PC and Studio-PC go back from 2019.", "R20.23: the later choice wins, "
                 "and it is listed again as \"Year changed on two computers\"."],
                H(("From Laptop: tags of 1 song", "11:20", False)) + hist1, s3, s2, step="4 · Settled automatically",
                say="When Laptop is back, its later choice, 2018, stands everywhere."),
        listed([again], s3, step="5 · Listed again",
               say="Listed again, between the two choices: Laptop's 2018 checked, the pin on Desktop's own 2019."),
        result(again, {0}, [], H(("Kept Laptop's Year for Small Hours", "11:30", True),
                                 ("From Laptop: tags of 1 song", "11:20", False)) + hist1, s3, s3,
               "6 · Choice: Laptop's 2018", "Nothing is written; the problem goes.", "keep-laptops"),
        result(again, {1}, [], H(("Year 2019 for Small Hours, Desktop's", "11:30", True),
                                 ("From Laptop: tags of 1 song", "11:20", False)) + hist1,
               ch(s3, "all", setf("A", Year="2019")), s3, "7 · Choice: Desktop's 2019",
               "2019 is written everywhere; the problem goes.", "keep-desktops"),
    ])


def c5c():
    s0 = ch(st(F(SH, "A", Year="2018")), ["Media-PC"], off())
    first = changed(Y, [("2018", ("Laptop",)), ("2019", ("Desktop",))])
    s1 = ch(s0, ["Desktop", "Laptop", "Studio-PC"], setf("A", Year="2019"))
    s2 = ch(s1, ["Media-PC"], setf("A", Year="2017"))
    s3 = ch(s2, "all", off(False), setf("A", Year="2017"))
    again = changed(Y, [("2017", ("Media-PC",)), ("2019", ("Desktop",))])
    hist1 = H(("Year 2019 for Small Hours, Desktop's", "11:00", False), ("From Laptop: tags of 1 song", "10:06", False))
    case("C5c", "A problem settled while one computer is away with its own edit", [
        listed([first], s0, step="1 · Before: listed",
               say="C1a's problem on Desktop; Media-PC went away after getting Laptop's 2018."),
        result(first, {1}, [], hist1, s1, s0, "2 · Choice while Media-PC is away",
               "Desktop chooses its own 2019 at 11:00; the computers it can reach get it.", "keep-desktops-while-away"),
        event([("Media-PC", "11:05", "Edit tags: Year 2017 (away, not having seen the choice)")], s2, s1,
              "3 · Meanwhile, on Media-PC", "Media-PC, still away, sets the year to 2017 at 11:05.", "media-pc-edits",
              screen="Media-PC"),
        settled(["Media-PC's edit and Desktop's choice were made apart: two changes of Year. The latest, Media-PC's "
                 "11:05, stands: 2017 everywhere, the choice of 2019 overruled."],
                H(("From Media-PC: tags of 1 song", "11:20", False)) + hist1, s3, s2, step="4 · Settled automatically",
                say="When Media-PC is back, its later edit, 2017, stands everywhere; Desktop's choice is listed against it."),
        listed([again], s3, step="5 · Listed",
               say="Year changed on two computers: Media-PC's 2017, held now, checked; the pin on Desktop's own 2019."),
        result(again, {0}, [], H(("Kept Media-PC's Year for Small Hours", "11:30", True),
                                 ("From Media-PC: tags of 1 song", "11:20", False)) + hist1, s3, s3,
               "6 · Choice: Media-PC's 2017", "2017 stays; the problem goes.", "keep-media-pcs"),
        result(again, {1}, [], H(("Year 2019 for Small Hours, Desktop's", "11:30", True),
                                 ("From Media-PC: tags of 1 song", "11:20", False)) + hist1,
               ch(s3, "all", setf("A", Year="2019")), s3, "7 · Choice: Desktop's 2019",
               "2019 is written everywhere again; the problem goes.", "keep-desktops"),
    ])


# ------------------------------------------------------------------ C6: the first pairing's differences
SF = GH + "04 Signal Fires.flac"
TW = GH + "01 Tidewater.flac"
TW_L = "Lumen Drift - Glass Harbor/01 Tidewater.flac"
NT = "Lumen Drift/Tide Tables/02 Neap Tide.flac"
NT_L = "Lumen Drift/Tide Tables (2022)/02 Neap Tide.flac"
DIFF = "differs between Desktop and Laptop"


def differs(song, field, vals, file, seed=11, also=()):
    """A song that differs between the two sides of the first pairing: each keeps its own until it is
    settled, so nothing is checked as the panel opens; the pin marks the screen's own value."""
    return prob(song, f"{field} {DIFF}", vals, file=file, seed=seed, kind="Differs", now=(), also=also)


def c6():
    base_d = [F(SF, "S", Year="2019"), F(TW, "T"), F(NT, "N", Title="Neap Tide")]
    base_l = [F(SF, "S", Year="2021"), F(TW_L, "T"), F(NT_L, "N", Title="Neap tide")]
    s0 = st()
    s0["Desktop"]["files"] = copy.deepcopy(base_d) + [F(GH + "02 Glass Harbor.flac", "G")]
    s0["Laptop"]["files"] = copy.deepcopy(base_l) + [F("Kestrel Union/Low Orbit/01 Low Orbit.flac", "K")]
    for c in ("Media-PC", "Studio-PC"):
        s0[c]["off"] = "Not paired yet"
    s1 = copy.deepcopy(s0)
    s1["Desktop"]["files"].append(F("Kestrel Union/Low Orbit/01 Low Orbit.flac", "K"))
    s1["Laptop"]["files"].append(F(GH + "02 Glass Harbor.flac", "G"))
    d, lp = ("Desktop",), ("Laptop",)
    yv = [(V("2019"), d), (V("2021"), lp)]
    tv = [(PLACE("Lumen Drift/Glass Harbor/"), d), (PLACE("Lumen Drift - Glass Harbor/"), lp)]
    nv = [(V("Neap Tide"), d), (V("Neap tide"), lp)]
    pv = [(PLACE("Lumen Drift/Tide Tables/"), d), (PLACE("Lumen Drift/Tide Tables (2022)/"), lp)]
    sf = differs("Signal Fires", "Year", yv, "04 Signal Fires.flac")
    tw_ = differs("Tidewater", "Place", tv, "01 Tidewater.flac")
    nt_t = differs("Neap Tide", "Title", nv, "02 Neap Tide.flac", 131, also=(f"Place {DIFF}",))
    nt_p = differs("Neap Tide", "Place", pv, "02 Neap Tide.flac", 131, also=(f"Title {DIFF}",))
    nt_p2 = differs("Neap Tide", "Place", pv, "02 Neap Tide.flac", 131)
    per = [sf, tw_, nt_t, nt_p]
    rows = []
    for words, vals in (("Signal Fires · Year", yv), ("Tidewater · Place", tv), ("Neap Tide · Title", nv),
                        ("Neap Tide · Place", pv)):
        rows += [("group", words)] + vals
    pair = prob("Differs between Desktop and Laptop", "3 songs", rows, artist=None, file="3 songs, 4 values", seed=None,
                kind="Differs", now=(), head="Differs between Desktop and Laptop",
                buttons=("Use Desktop's", "Use Laptop's"), title="Desktop and Laptop", sub="The first pairing")

    def both(fn):
        return ch(s1, ["Desktop", "Laptop"], fn)
    sy = both(setf("S", Year="2021"))
    sd = ch(s1, ["Laptop"], setf("S", Year="2019"), mv("T", TW), setf("N", Title="Neap Tide"), mv("N", NT))
    sl = ch(s1, ["Desktop"], setf("S", Year="2021"), mv("T", TW_L), setf("N", Title="Neap tide"), mv("N", NT_L))
    done = "Nothing left to settle: the pairing's songs are one library and sync from now on."
    case("C6", "The first pairing: songs that differ", [
        before([("Desktop", "", "Its own: Signal Fires 2019, Tidewater in Glass Harbor/, Neap Tide"),
                ("Laptop", "", "Its own: Signal Fires 2021, Tidewater in another folder, Neap tide"),
                ("Laptop", "10:00", "Pairs with Desktop for the first time: \"Make them one library?\" Yes")], s0, s0,
               note="Media-PC and Studio-PC aren't part of this pairing yet. This case's screen is Laptop's.", screen="Laptop",
               say="Two libraries set up apart are paired; three songs match by sound but differ in tags, place or both."),
        settled(["What agrees and what one side lacks syncs at once: Desktop gets Low Orbit, Laptop gets 02 Glass Harbor.",
                 "Each song that differs keeps each computer's own version, and doesn't sync, until it is settled "
                 "(R20.22)."], H(("From Desktop: 1 song added", "10:01", False)), s1, s0, screen="Laptop",
                say="The songs only one side had are sent; the three that differ stay as each computer had them."),
        listed(per, s1, sel=nt_t, opt="Option A: a row per song and field", slug="listed-option-a-per-field",
               step="3 · Listed, Option A", screen="Laptop", fill=False,
               say="Option A: a row per song and field, each settled alone. Nothing is checked, as the two sides hold "
                   "different values; the pin marks Laptop's own."),
        listed([pair], s1, opt="Option B: one row for the pairing", slug="listed-option-b-pairing",
               step="4 · Listed, Option B", screen="Laptop", fill=False, hover=("Use Desktop's", "Use Desktop's for all 3"),
               say="Option B: one row for the pairing; its panel lists the songs with a choice each, and Use Desktop's "
                   "or Use Laptop's chooses for all."),
        result(sf, {1}, [tw_, nt_t, nt_p], H(("Year 2021 for Signal Fires, Laptop's", "11:00", True)), sy, s1,
               "5 · Option A: Signal Fires, Laptop's", "Signal Fires takes Laptop's 2021 on Desktop too, and syncs from "
               "now on.", "option-a-signal-fires-laptops", screen="Laptop", fill=False, before_=per),
        result(nt_t, {0}, [sf, tw_, nt_p2], H(("Title Neap Tide for Neap Tide, Desktop's", "11:00", True)),
               both(setf("N", Title="Neap Tide")), s1, "6 · Option A: Neap Tide's title, Desktop's",
               "Only the title is settled, Desktop's \"Neap Tide\"; its place still differs and stays listed, selected "
               "next.", "option-a-neap-tide-title", screen="Laptop", fill=False, before_=per, after_sel=nt_p2),
        result(pair, (), [], H(("Desktop's for 3 songs", "11:00", True)), sd, s1, "7 · Option B: Use Desktop's",
               "Laptop takes Desktop's values and places for all three: its files are retagged and moved; nothing goes "
               "to a trash.", "option-b-use-desktops", screen="Laptop", press="Use Desktop's",
               tip="Use Desktop's for all 3", fill=False, after_note=done),
        result(pair, (), [], H(("Laptop's for 3 songs", "11:00", True)), sl, s1, "8 · Option B: Use Laptop's",
               "Desktop takes Laptop's values and places for all three.", "option-b-use-laptops", screen="Laptop",
               press="Use Laptop's", tip="Use Laptop's for all 3", fill=False, after_note=done),
    ])


BUILDERS = (c1a, c1b, c1c, c1d, c1g, c1e, c1f, c2a, c2b, c2c, c2d, c3a, c3b, c3c, c4a, c4b, c4c, c4d, c4e,
            c5a, c5b, c5c, c6)


def frame_name(cid, fr):
    return f"conflicts/{cid}-{fr['n']}-{fr['slug']}"


def main(filters):
    R.QGuiApplication(sys.argv[:1])
    (R.OUT / "conflicts").mkdir(exist_ok=True)
    for b in BUILDERS:
        b()
    for cid, name, frames in CASES:
        if filters and not any(f == cid or cid.startswith(f) for f in filters):
            continue
        for fr in frames:
            def fn(p, fr=fr):
                draw(p, cid, name, fr)
            del PROBLEMS[:]
            R.render(frame_name(cid, fr), fn)
            print(frame_name(cid, fr), *(f"\n    {k}: {w}" for k, w in sorted(set(PROBLEMS))))


if __name__ == "__main__":
    main(sys.argv[1:])

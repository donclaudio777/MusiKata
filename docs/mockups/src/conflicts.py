"""Draws the sync conflicts' decision aids: every case of R20.21 and R20.22, and the combinations
the rules make possible, as labelled frames, each one picture.

    python docs/mockups/src/conflicts.py [case-filter ...]

These are aids for the owner's decisions on #176, not the app's mockups: render.py's own screens
are untouched, and the frames go to docs/mockups/conflicts/, indexed by its README. Each case is a
sequence: Before (what each computer did, apart), Settled automatically (R20.21's middle column, as
A8.11 merges), Listed (the listing on Studio-PC, as L40 draws it) and a Result per choice. Where R20
and A8 leave a case open (mostly three or more computers in one conflict, as A8.11 finds conflicts
between two entries), each plausible option is its own labelled sequence. Every frame has "What
each computer holds": the four computers' files, the fields in question and their trash, what
changed since the frame before marked, and `check` holds every sequence to Principle 5: a file
leaves a computer only for its trash or another place.
"""

import copy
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
AX, AW = 20, 600          # the app's part
HX, HW = 640, 620         # what each computer holds


def caption(p, cid, name, step, say):
    rect(p, 0, 0, W, CAP_H, 0, "side")
    line(p, 0, CAP_H - 0.5, W, CAP_H - 0.5, "borderStrong")
    x = 20 + text(p, 20, 10, cid, 16, "accentHi", 700, h=26)
    x += text(p, x + 10, 10, name, 16, "text", 700, h=26, w=760) + 24
    sw = tw(step, 12, 700) + 24
    rect(p, x, 12, sw, 22, 11, "accentSoft")
    text(p, x, 12, step, 12, "accentHi", 700, w=sw, h=22, align="center")
    para(p, 20, 44, W - 40, say, 13, "#c9cdd8")


def label(p, x, y, words):
    text(p, x, y, words.upper(), 10.5, "faint", 700, h=18)
    return y + 22


def holdings(p, s, base, screen):
    """The four computers, what each holds: its files (path, then the fields in question), what left a
    place since the frame before (struck, and where it went), and its trash; what changed marked."""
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
        ph = 30 + 19 * len(rows) + 6
        if h["off"]:
            p.setOpacity(0.42)
        rect(p, HX, y, HW, ph, 10, "surface", "border")
        icon(p, "computer", HX + 18, y + 15, 14, "accentHi" if c == screen else "muted")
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
            if kind == "empty":
                icon(p, "trash", xx + 4, ry + 9, 12, "faint")
                text(p, xx + 16, ry, "Trash: empty", 11.5, "faint", h=18)
            elif kind == "trash":
                icon(p, "trash", xx + 4, ry + 9, 12, "accentHi" if note else "muted")
                if note:
                    rect(p, HX + 9, ry + 6, 6, 6, 3, "accent")
                xx += 16 + text(p, xx + 16, ry, "Trash: " + x["path"], 11.5, "accentHi" if note else "muted",
                                h=18, mono=True, w=HW - 60)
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
                fx = fields(p, xx + fw + 12, ry, x, old, "#c9cdd8")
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
        icon(p, "computer", AX + 18, y + 18, 15, "accentHi")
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


def history(p, y, entries, who="Studio-PC"):
    """Change history on `who`: each entry, its time and its Undo; the newest first, marked. As many
    of the newest as there is room for, three at most: the rest are as the frames before show."""
    room = max(1, min(3, int((R.H - 8 - y - 22) // 38)))
    y = label(p, AX, y, f"{who}'s Change history")
    for words, when, new in entries[:room]:
        rect(p, AX, y, AW, 34, 8, "accentSoft" if new else "surface", "accent" if new else "border")
        icon(p, "undo", AX + 16, y + 17, 13, "accentHi" if new else "muted")
        text(p, AX + 32, y, words, 12.5, "text" if new else "#c9cdd8", 600 if new else 400, h=34, w=AW - 180)
        text(p, AX + AW - 150, y, when, 11.5, "faint", h=34, w=60, align="right")
        button(p, AX + AW - 80, y + 5, "Undo", "ghost", h=24, w=68, size=11.5)
        y += 38
    return y + 6


def row_lines_w(lines_):
    return max([sum(tw(t, 12.5) for t, _ in ln) for ln in lines_] or [0])


def listing(p, x, y, w, L, press=None, tip=None):
    """A listing of Sync's group as L40 draws it: its heading (and its choices for all, icon-only)
    and its rows, each a song with its values and its own choices: at the row's right where they
    fit, else on a line under its values. `press`, (row, choice) under the pointer. Returns its
    height and the pointer's place."""
    rows = L.get("rows", [])
    at = None

    def layout(r):
        title, artist, lines_, choices = r
        cw = sum(tw(c, 12, 600) + 32 for c in choices) + 6 * max(0, len(choices) - 1)
        right = 44 + row_lines_w(lines_) + 24 + cw + 12 <= w and 44 + tw(title + artist, 13) + 60 + cw <= w
        return cw, right, 26 + 20 * len(lines_) + (0 if right or not choices else 34) + 8

    gh = 42 + sum(layout(r)[2] for r in rows) + (26 if L.get("more") else 0) + 6
    rect(p, x, y, w, gh, 12, "surface", "border")
    icon(p, "attention", x + 20, y + 21, 14, L.get("tone", "warn"), 1.8)
    tx = x + 36 + text(p, x + 36, y + 7, L["head"], 13.5, "text", 700, h=28, w=w - 150) + 8
    if L.get("words"):
        tx += text(p, tx, y + 7, "·", 12.5, "muted", h=28) + 4
        text(p, tx, y + 7, L["words"], 12.5, "muted", h=28, w=x + w - tx - 90)
    icons_ = L.get("icons", ())
    bx = x + w - 12 - 34 * len(icons_) - 8 * max(0, len(icons_) - 1)
    for ic, _tip in icons_:
        hov = press == ("icon", ic)
        R.icon_button(p, bx, y + 6, ic, hover=hov)
        if hov:
            at = (bx + 17, y + 21)
        bx += 42
    ry = y + 42
    for i, r in enumerate(rows):
        title, artist, lines_, choices = r
        cw, right, rh = layout(r)
        line(p, x + 12, ry - 0.5, x + w - 12, ry - 0.5, "border")
        R.checkbox(p, x + 16, ry + 8, False)
        t = text(p, x + 44, ry + 4, title, 13, "text", 600, h=20)
        if artist:
            text(p, x + 44 + t, ry + 4, f" · {artist}", 12.5, "muted", h=20)
        for j, parts in enumerate(lines_):
            R.runs(p, x + 44, ry + 26 + 20 * j, parts, 12.5, h=20, w=w - 56 - (cw + 24 if right else 0))
        if right:
            cx_, cy_ = x + w - 12 - cw, ry + (rh - 8 - 26) / 2 + 2
        else:
            cx_, cy_ = x + 44, ry + 26 + 20 * len(lines_) + 4
        for c in choices:
            bw = tw(c, 12, 600) + 32
            if press == (i, c):
                rect(p, cx_, cy_, bw, 26, 9, "hover", "accent", 1.4)
                text(p, cx_, cy_, c, 12, "text", 600, w=bw, h=26, align="center")
                at = (cx_ + bw * 0.6, cy_ + 13)
            else:
                button(p, cx_, cy_, c, "ghost", h=26, w=bw, size=12)
            cx_ += bw + 6
        ry += rh
    if L.get("more"):
        text(p, x + 44, ry, L["more"], 12.5, "accentHi", 600, h=24)
    return gh, at


def listings(p, y, ls, press=None, tip=None):
    """Listings one under another; returns where they end and the pointer's place."""
    at = None
    for k, L in enumerate(ls):
        h, a = listing(p, AX, y, AW, L, press[1] if press and press[0] == k else None)
        at = a or at
        y += h + 8
    return y, at


# ------------------------------------------------------------------ frames
def before(acts, s, base, note="None of them had seen the others' change: they were made apart.", step="1 · Before",
           say=None, slug="before", screen="Studio-PC"):
    return dict(step=step, slug=slug, say=say, s=s, base=base, app=("did", acts, note), screen=screen)


def settled(lines_, hist, s, base, step="2 · Settled automatically", say=None, slug="settled", screen="Studio-PC"):
    return dict(step=step, slug=slug, say=say, s=s, base=base, app=("auto", lines_, hist), screen=screen)


def listed(variants, s, step="3 · Listed", say=None, slug="listed", screen="Studio-PC", tip=None):
    return dict(step=step, slug=slug, say=say, s=s, base=s, app=("listed", variants, tip), screen=screen)


def result(pressed_ls, press, after_ls, hist, s, base, step, say, slug, screen="Studio-PC", after_note=None,
           tip=None):
    return dict(step=step, slug=slug, say=say, s=s, base=base,
                app=("result", pressed_ls, press, after_ls, hist, after_note, tip), screen=screen)


def event(acts, s, base, step, say, slug, note=None, hist=None, ls=None, screen="Studio-PC"):
    return dict(step=step, slug=slug, say=say, s=s, base=base, app=("event", acts, note, hist, ls), screen=screen)


def draw(p, cid, name, fr):
    R.rect(p, 0, 0, W, R.H, 0, "bg")
    caption(p, cid, name, fr["step"], fr["say"])
    screen = fr.get("screen", "Studio-PC")
    kind = fr["app"][0]
    y = 100
    at, tipw, on_icon = None, None, False
    if kind == "did":
        _, acts, note = fr["app"]
        y = did(p, label(p, AX, y, "What each computer did, apart"), acts, note)
    elif kind == "auto":
        _, lines_, hist = fr["app"]
        y = notes(p, label(p, AX, y, "What the merge did, the same on every computer"), lines_)
        if hist:
            y = history(p, y, hist, screen)
    elif kind == "listed":
        _, variants, tip = fr["app"]
        for vlabel, ls in variants:
            y = label(p, AX, y, f"{screen} · Needs attention › Sync" + (f" · {vlabel}" if vlabel else ""))
            y, a = listings(p, y, ls, press=tip[0] if tip else None)
            on_icon = bool(tip) and tip[0][1][0] == "icon"
            at = at or a
            y += 8
        tipw = tip[1] if tip else None
        x = AX
        for words in fr.get("extra", ()):   # buttons drawn under the listing
            x += button(p, x, y - 4, words, "ghost", h=30, size=12.5) + 8
    elif kind == "result":
        _, pressed_ls, press, after_ls, hist, after_note, tip = fr["app"]
        y = label(p, AX, y, f"Pressed on {screen}")
        y, at = listings(p, y, pressed_ls, press)
        tipw, on_icon = tip, press[1][0] == "icon"
        y = label(p, AX, y + 6, f"Afterwards, on {screen} · Needs attention › Sync")
        if after_ls:
            y, _ = listings(p, y, after_ls)
        else:
            rect(p, AX, y, AW, 34, 8, None, "border", dash=[3, 3])
            text(p, AX + 14, y, after_note or "Nothing left to settle: the listing is gone.", 12.5, "muted", h=34)
            y += 42
        if hist:
            y = history(p, y + 4, hist, screen)
    elif kind == "event":
        _, acts, note, hist, ls = fr["app"]
        y = did(p, label(p, AX, y, "Then"), acts, note)
        if ls:
            y = label(p, AX, y, f"{screen} · Needs attention › Sync")
            y, _ = listings(p, y, ls)
        if hist:
            y = history(p, y + 4, hist, screen)
    if y > R.H - 4:
        PROBLEMS.append(("too tall", "the app's part"))
    holdings(p, fr["s"], fr["base"], screen)
    if at:
        if tipw and on_icon:   # a heading's icon: its tooltip beside it, in the heading's room, the rows in view
            tooltip(p, at[0] - 17 - 8 - tw(tipw, 12) - 24, at[1] - 15, tipw)
        elif tipw:
            tooltip(p, min(at[0] - 20, AX + AW - tw(tipw, 12) - 24), at[1] + 20, tipw)
        pointer(p, at[0] + 4, at[1] + 4)


def case(cid, name, frames):
    for i, fr in enumerate(frames, 1):
        fr["n"] = i
        fr["say"] = fr["say"] or ""
    check(cid, frames)
    CASES.append((cid, name, frames))


# ------------------------------------------------------------------ listings, by kind
def changed(rows, words=None, icons=()):
    return {"head": "Changed on two computers", "words": words or f"{len(rows)} song" + ("s" if len(rows) > 1 else ""),
            "rows": rows, "icons": icons}


def crow(title, field, now, others, choices, now_by=None):
    """A row of Changed on two computers: the value now, whose (`now_by`, named labels only), then
    each other value and whose."""
    parts = [(field + " ", "faint"), (now, "text")]
    if now_by:
        parts.append((f" ({now_by}'s, now)", "faint"))
    for who, v in others:
        parts += [("  ·  ", "faint"), (f"{who}'s {v}", "muted")]
    return (title, "Lumen Drift", [parts], choices)


def two_files(rows, head="Two files for one song", words="1 song"):
    return {"head": head, "words": words, "rows": rows}


def moved(rows, head="Moved on two computers", words="1 song"):
    return {"head": head, "words": words, "rows": rows}


def deleted(rows, head="Deleted on Desktop, edited on Laptop", words="1 song"):
    return {"head": head, "words": words, "rows": rows}


def H(*entries):
    return list(entries)


Y = "Year"
T0, T1, T2, T3, T4 = "10:02", "10:05", "10:07", "10:03", "10:04"


# ------------------------------------------------------------------ C1: the same field set two ways
def c1a():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(s0, ["Desktop"], setf("A", Year="2019")), ["Laptop"], setf("A", Year="2018"))
    s2 = ch(s0, "all", setf("A", Year="2018"))
    r20 = [changed([crow("Small Hours", Y, "2018", [("Desktop", "2019")], ("Keep", "2019"))])]
    named = [changed([crow("Small Hours", Y, "2018", [("Desktop", "2019")], ("Keep Laptop's", "Keep Desktop's"),
                           now_by="Laptop")])]
    hist0 = H(("From Laptop: tags of 1 song", "10:06", False), ("From Desktop: tags of 1 song", "10:03", False))
    s_d = ch(s2, "all", setf("A", Year="2019"))
    case("C1a", "Same field, two computers, two values", [
        before([("Desktop", T0, "Edit tags: Year 2020 → 2019"), ("Laptop", T1, "Edit tags: Year 2020 → 2018"),
                ("Media-PC", "", "nothing"), ("Studio-PC", "", "nothing")], s1, s0,
               say="Desktop and Laptop each fix the year of Small Hours while apart, to different years."),
        settled(["Both changed Year, so they conflict. The latest change wins everywhere: Laptop's 2018 "
                 "(10:05 is later than 10:02).", "Desktop's own 2019 is replaced by 2018; the listing keeps 2019 "
                 "so nothing is lost (R20.21)."], hist0, s2, s1,
                say="Every computer ends with Laptop's 2018, the later change; Desktop's 2019 is kept only in the listing."),
        listed([("Option: R20's words", r20), ("Option: named by computer", named)], s2,
               say="Studio-PC lists the song with both values. Two ways to word the buttons are shown."),
        result(named, (0, (0, "Keep Laptop's")), None,
               H(("Kept Laptop's Year for Small Hours", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: Keep Laptop's", "Keep Laptop's (R20: Keep) changes no file: the listing goes on every "
               "computer, and the choice is a Change history entry that Undo reverses.", "keep-laptops"),
        result(named, (0, (0, "Keep Desktop's")), None,
               H(("Year 2019 for Small Hours, Desktop's", "11:00", True)) + hist0, s_d, s2,
               "5 · Choice: Keep Desktop's", "Keep Desktop's (R20: the button 2019) writes 2019 on every computer, "
               "as an ordinary change that syncs; the listing goes everywhere.", "keep-desktops"),
    ])


def c1b():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(ch(s0, ["Desktop"], setf("A", Year="2019")), ["Laptop"], setf("A", Year="2018")), ["Media-PC"],
            setf("A", Year="2017"))
    s2 = ch(s0, "all", setf("A", Year="2017"))
    hist0 = H(("From Media-PC: tags of 1 song", "10:08", False), ("From Laptop: tags of 1 song", "10:06", False),
              ("From Desktop: tags of 1 song", "10:03", False))
    pairs = [changed([
        crow("Small Hours", Y, "2018", [("Desktop", "2019")], ("Keep", "2019")),
        crow("Small Hours", Y, "2017", [("Desktop", "2019")], ("Keep", "2019")),
        crow("Small Hours", Y, "2017", [("Laptop", "2018")], ("Keep", "2018"))], words="3 listings, 1 song")]
    winner = [changed([
        crow("Small Hours", Y, "2017", [("Desktop", "2019")], ("Keep Media-PC's", "Keep Desktop's"), "Media-PC"),
        crow("Small Hours", Y, "2017", [("Laptop", "2018")], ("Keep Media-PC's", "Keep Laptop's"), "Media-PC")],
        words="2 listings, 1 song")]
    one_r20 = [{"head": "Changed on three computers", "words": "1 song", "rows": [
        crow("Small Hours", Y, "2017", [("Desktop", "2019"), ("Laptop", "2018")], ("Keep", "2019", "2018"))]}]
    one = [{"head": "Changed on three computers", "words": "1 song", "rows": [
        crow("Small Hours", Y, "2017", [("Desktop", "2019"), ("Laptop", "2018")],
             ("Keep Media-PC's", "Keep Desktop's", "Keep Laptop's"), "Media-PC")]}]
    after = lambda v: ch(s2, "all", setf("A", Year=v))  # noqa: E731
    case("C1b", "Same field, three computers, three values", [
        before([("Desktop", T0, "Edit tags: Year 2020 → 2019"), ("Laptop", T1, "Edit tags: Year 2020 → 2018"),
                ("Media-PC", T2, "Edit tags: Year 2020 → 2017"), ("Studio-PC", "", "nothing")], s1, s0,
               say="Three computers set the same field to three different years, none seeing the others."),
        settled(["A8.11 compares two entries at a time; whichever order a computer applies them in, the latest "
                 "stands: Media-PC's 2017 (10:07).", "What is listed is what R20 and A8 leave open with three: the "
                 "next three frames are the options."], hist0, s2, s1,
                say="Every computer ends with 2017, the latest of the three; how the losers are listed is open."),
        listed([("Option A: a listing per pair of changes (A8.11 as written)", pairs)], s2, slug="listed-option-a-pairs",
               step="3 · Listed, Option A",
               say="Option A: every pair of conflicting changes is its own listing: three for one song, and the first "
                   "one's \"Keep\" keeps 2018, which is no longer the value."),
        listed([("Option B: the winner against each other value", winner)], s2, slug="listed-option-b-winner",
               step="4 · Listed, Option B",
               say="Option B: only the change that won is paired with each change that lost: two listings, each "
                   "with the value now."),
        listed([("Option C, R20's words", one_r20), ("Option C, named by computer", one)], s2,
               slug="listed-option-c-one", step="5 · Listed, Option C",
               say="Option C: one listing for the song and field, with every value and whose it is."),
        result(one, (0, (0, "Keep Media-PC's")), None, H(("Kept Media-PC's Year for Small Hours", "11:00", True)) + hist0,
               s2, s2, "6 · Choice: Keep Media-PC's", "Option C: keeping the value that won changes no file; the "
               "listing goes everywhere.", "keep-media-pcs"),
        result(one, (0, (0, "Keep Desktop's")), None,
               H(("Year 2019 for Small Hours, Desktop's", "11:00", True)) + hist0, after("2019"), s2,
               "7 · Choice: Keep Desktop's", "Option C: Desktop's 2019 is written everywhere, a change of its own; "
               "the listing goes.", "keep-desktops"),
        result(one, (0, (0, "Keep Laptop's")), None,
               H(("Year 2018 for Small Hours, Laptop's", "11:00", True)) + hist0, after("2018"), s2,
               "8 · Choice: Keep Laptop's", "Option C: Laptop's 2018 is written everywhere; the listing goes.",
               "keep-laptops"),
        result(pairs, (0, (0, "2019")), None, H(("Year 2019 for Small Hours", "11:00", True)) + hist0, after("2019"), s2,
               "9 · Option A: a choice in one listing", "Option A: choosing 2019 in the first listing is a later change "
               "of Year, so it settles all three listings at once (A8.11: a field changed after a listing settles "
               "it).", "option-a-one-choice-settles-all"),
    ])


def c1c():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = s0
    for c, v in (("Laptop", "2018"), ("Studio-PC", "2017"), ("Desktop", "2019"), ("Media-PC", "2019")):
        s1 = ch(s1, [c], setf("A", Year=v))
    s2 = ch(s0, "all", setf("A", Year="2019"))
    hist0 = H(("From Media-PC: tags of 1 song", "10:08", False), ("From Desktop: tags of 1 song", "10:05", False),
              ("From Laptop: tags of 1 song", "10:02", False))
    pairs = [changed([
        crow("Small Hours", Y, "2019", [("Media-PC", "2019")], ("Keep", "2019")),
        crow("Small Hours", Y, "2019", [("Laptop", "2018")], ("Keep", "2018")),
        crow("Small Hours", Y, "2019", [("Studio-PC", "2017")], ("Keep", "2017")),
        crow("Small Hours", Y, "2019", [("Laptop", "2018")], ("Keep", "2018")),
        crow("Small Hours", Y, "2019", [("Studio-PC", "2017")], ("Keep", "2017")),
        crow("Small Hours", Y, "2017", [("Laptop", "2018")], ("Keep", "2018"))], words="6 listings, 1 song")]
    winner = [changed([
        crow("Small Hours", Y, "2019", [("Laptop", "2018")], ("Keep Media-PC's", "Keep Laptop's"), "Media-PC"),
        crow("Small Hours", Y, "2019", [("Studio-PC", "2017")], ("Keep Media-PC's", "Keep Studio-PC's"), "Media-PC")],
        words="2 listings, 1 song")]
    one = [{"head": "Changed on four computers", "words": "1 song", "rows": [
        ("Small Hours", "Lumen Drift", [[(Y + " ", "faint"), ("2019", "text"), (" (Desktop's and Media-PC's, now)", "faint")],
                                        [("Laptop's 2018  ·  Studio-PC's 2017", "muted")]],
         ("Keep 2019", "Keep Laptop's", "Keep Studio-PC's"))]}]
    after = lambda v: ch(s2, "all", setf("A", Year=v))  # noqa: E731
    case("C1c", "Same field, four computers: two agree, two differ", [
        before([("Laptop", "10:01", "Edit tags: Year 2020 → 2018"), ("Studio-PC", "10:03", "Edit tags: Year 2020 → 2017"),
                ("Desktop", "10:04", "Edit tags: Year 2020 → 2019"), ("Media-PC", "10:06", "Edit tags: Year 2020 → 2019")],
               s1, s0, say="All four set the year apart: Desktop and Media-PC both choose 2019, Laptop 2018, Studio-PC 2017."),
        settled(["The latest change is Media-PC's (10:06), so 2019 stands everywhere; Desktop's 2019 agrees with it.",
                 "Whether two changes to the same value are a conflict at all, and how the other two are listed, is "
                 "open: the options follow."], hist0, s2, s1,
                say="Every computer ends with 2019, which two of them chose."),
        listed([("Option A: a listing per pair (A8.11 as written)", pairs)], s2, slug="listed-option-a-pairs",
               step="3 · Listed, Option A",
               say="Option A: six pairs, six listings, one of them between two equal values (Desktop's and "
                   "Media-PC's 2019)."),
        listed([("Option B: the winner against each other value; equal values not listed", winner)], s2,
               slug="listed-option-b-winner", step="4 · Listed, Option B",
               say="Option B: the winning change against each different value: two listings, the equal value not listed."),
        listed([("Option C: one listing, equal values together", one)], s2, slug="listed-option-c-one",
               step="5 · Listed, Option C",
               say="Option C: one listing for the song and field, the value two computers chose shown once with both names."),
        result(one, (0, (0, "Keep 2019")), None, H(("Kept Year 2019 for Small Hours", "11:00", True)) + hist0, s2, s2,
               "6 · Choice: Keep 2019", "Option C: keeping the value that won changes no file; the listing goes.",
               "keep-2019"),
        result(one, (0, (0, "Keep Laptop's")), None, H(("Year 2018 for Small Hours, Laptop's", "11:00", True)) + hist0,
               after("2018"), s2, "7 · Choice: Keep Laptop's", "Option C: Laptop's 2018 is written everywhere.",
               "keep-laptops"),
        result(one, (0, (0, "Keep Studio-PC's")), None,
               H(("Year 2017 for Small Hours, Studio-PC's", "11:00", True)) + hist0, after("2017"), s2,
               "8 · Choice: Keep Studio-PC's", "Option C: Studio-PC's own 2017 is written everywhere.", "keep-studio-pcs"),
    ])


def c1d():
    s0 = st(F(SH, "A", Year="2020", Genre="Pop"))
    s1 = ch(ch(s0, ["Desktop"], setf("A", Year="2019", Genre="Electronic")), ["Laptop"],
            setf("A", Year="2018", Genre="Ambient"))
    s2 = ch(s0, "all", setf("A", Year="2018", Genre="Ambient"))
    hist0 = H(("From Laptop: tags of 1 song", "10:06", False), ("From Desktop: tags of 1 song", "10:03", False))
    whole = [changed([("Small Hours", "Lumen Drift",
                       [[("Year ", "faint"), ("2018", "text"), ("  ·  Desktop's 2019", "muted")],
                        [("Genre ", "faint"), ("Ambient", "text"), ("  ·  Desktop's Electronic", "muted")]],
                       ("Keep Laptop's", "Keep Desktop's"))])]
    per_field = [changed([("Small Hours", "Lumen Drift",
                           [[("Year ", "faint"), ("2018", "text"), ("  ·  Desktop's 2019", "muted")],
                            [("Genre ", "faint"), ("Ambient", "text"), ("  ·  Desktop's Electronic", "muted")]],
                           ("Keep Laptop's", "Keep Desktop's", "Desktop's Year", "Desktop's Genre"))])]
    two = [changed([crow("Small Hours", Y, "2018", [("Desktop", "2019")], ("Keep Laptop's", "Keep Desktop's"), "Laptop"),
                    ("Small Hours", "Lumen Drift", [[("Genre ", "faint"), ("Ambient", "text"), (" (Laptop's, now)", "faint"),
                                                     ("  ·  Desktop's Electronic", "muted")]],
                     ("Keep Laptop's", "Keep Desktop's"))], words="2 listings, 1 song")]
    case("C1d", "Two fields of one song, each set two ways in one save", [
        before([("Desktop", T0, "Edit tags: Year 2019, Genre Electronic (one save)"),
                ("Laptop", T1, "Edit tags: Year 2018, Genre Ambient (one save)")], s1, s0,
               say="Desktop and Laptop each change Year and Genre of Small Hours in one save, differently."),
        settled(["Two entries, each setting both fields: Laptop's is the later, so 2018 and Ambient stand everywhere.",
                 "A8.11 names a listing by the song and its two entries, so this is one listing holding both fields; "
                 "what its buttons do is open."], hist0, s2, s1,
                say="Every computer ends with Laptop's 2018 and Ambient."),
        listed([("Option A: one listing, the choice for both fields", whole)], s2, slug="listed-option-a-whole",
               step="3 · Listed, Option A", say="Option A: one listing, both fields; a choice takes one computer's values "
               "for both."),
        listed([("Option B: one listing, a choice per field too", per_field)], s2, slug="listed-option-b-per-field",
               step="4 · Listed, Option B", say="Option B: one listing with a choice for both fields and one for each field."),
        listed([("Option C: a listing per field", two)], s2, slug="listed-option-c-two",
               step="5 · Listed, Option C", say="Option C: a listing for each field, as if they had been two conflicts."),
        result(whole, (0, (0, "Keep Desktop's")), None,
               H(("Year 2019 and Genre Electronic for Small Hours, Desktop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("A", Year="2019", Genre="Electronic")), s2, "6 · Choice: Keep Desktop's",
               "Options A and B: Desktop's values for both fields are written everywhere; the listing goes.",
               "keep-desktops"),
        result(per_field, (0, (0, "Desktop's Year")), [changed([("Small Hours", "Lumen Drift",
               [[("Genre ", "faint"), ("Ambient", "text"), ("  ·  Desktop's Electronic", "muted")]],
               ("Keep Laptop's", "Keep Desktop's"))])],
               H(("Year 2019 for Small Hours, Desktop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("A", Year="2019")), s2, "7 · Choice: Desktop's Year only",
               "Option B (or C's Year listing): only Year takes Desktop's 2019; Genre stays listed until chosen.",
               "desktops-year-only"),
        result(whole, (0, (0, "Keep Laptop's")), None,
               H(("Kept Laptop's Year and Genre for Small Hours", "11:00", True)) + hist0, s2, s2,
               "8 · Choice: Keep Laptop's", "Keeping the values that won changes no file; the listing goes.",
               "keep-laptops"),
    ])


def c1g():
    s0 = st(F(SH, "A", Year="2020", Genre="Pop"))
    s1 = ch(ch(s0, ["Desktop"], setf("A", Year="2019", Genre="Electronic")), ["Laptop"],
            setf("A", Year="2018", Genre="Ambient"))
    s2 = ch(s0, "all", setf("A", Year="2018", Genre="Electronic"))
    hist0 = H(("From Laptop: tags of 1 song", "10:06", False), ("From Desktop: tags of 1 song", "10:04", False))
    two = [changed([crow("Small Hours", Y, "2018", [("Desktop", "2019")], ("Keep Laptop's", "Keep Desktop's"), "Laptop"),
                    ("Small Hours", "Lumen Drift", [[("Genre ", "faint"), ("Electronic", "text"),
                                                     (" (Desktop's, now)", "faint"), ("  ·  Laptop's Ambient", "muted")]],
                     ("Keep Desktop's", "Keep Laptop's"))], words="2 listings, 1 song")]
    case("C1g", "Two fields of one song, each set in its own save", [
        before([("Laptop", "10:01", "Edit tags: Genre Ambient"), ("Desktop", T0, "Edit tags: Year 2019"),
                ("Desktop", T3, "Edit tags: Genre Electronic"), ("Laptop", T1, "Edit tags: Year 2018")], s1, s0,
               say="The same two fields as C1d, but each changed in its own save, at different times."),
        settled(["Four entries, two conflicts: Year's latest is Laptop's (10:05), Genre's is Desktop's (10:03).",
                 "So the song ends with values from two computers: 2018 from Laptop, Electronic from Desktop."],
                hist0, s2, s1, say="Every computer ends with Laptop's Year and Desktop's Genre: each field has its own winner."),
        listed([("Two listings, as A8.11 names them", two)], s2,
               say="Two listings for one song, the winner of each named; no option here, A8 settles it."),
        result(two, (0, (1, "Keep Laptop's")), [changed([crow("Small Hours", Y, "2018", [("Desktop", "2019")],
                                                                ("Keep Laptop's", "Keep Desktop's"), "Laptop")])],
               H(("Genre Ambient for Small Hours, Laptop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("A", Genre="Ambient")), s2, "4 · Choice: Genre, Keep Laptop's",
               "Laptop's Ambient is written everywhere; the Year listing stays until it is chosen too.",
               "genre-keep-laptops"),
        result(two, (0, (0, "Keep Desktop's")), [changed([("Small Hours", "Lumen Drift", [[("Genre ", "faint"),
               ("Electronic", "text"), (" (Desktop's, now)", "faint"), ("  ·  Laptop's Ambient", "muted")]],
               ("Keep Desktop's", "Keep Laptop's"))])],
               H(("Year 2019 for Small Hours, Desktop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("A", Year="2019")), s2, "5 · Choice: Year, Keep Desktop's",
               "Desktop's 2019 is written everywhere; the Genre listing stays.", "year-keep-desktops"),
    ])


def c1e():
    alb = GH + "(12 songs)"
    s0 = st(F(alb, "album", Year="2020"))
    s1 = ch(ch(s0, ["Desktop"], setf("album", Year="2019")), ["Laptop"], setf("album", Year="2018"))
    s2 = ch(s0, "all", setf("album", Year="2018"))
    hist0 = H(("From Laptop: tags of 12 songs", "10:06", False), ("From Desktop: tags of 12 songs", "10:03", False))
    rows12 = [crow(t, Y, "2018", [("Desktop", "2019")], ("Keep", "2019")) for t in R.GLASS[:3]]
    per_song = [changed(rows12, words="12 songs", icons=(("check", "Keep the latest value for all 12"),
                                                         ("undo", "Use Desktop's for all 12"))) | {"more": "…and 9 more"}]
    album = [{"head": "Changed on two computers", "words": "12 songs", "rows": [
        ("Glass Harbor", "12 songs", [[("Year ", "faint"), ("2018", "text"), (" (Laptop's, now)", "faint"),
                                       ("  ·  Desktop's 2019", "muted")]], ("Keep Laptop's", "Keep Desktop's"))]}]
    case("C1e", "One field set two ways on a whole album", [
        before([("Desktop", T0, "Edit tags on Glass Harbor's 12 songs: Year 2019"),
                ("Laptop", T1, "Edit tags on Glass Harbor's 12 songs: Year 2018")], s1, s0,
               say="Desktop and Laptop each set the year of a whole album, 12 songs, in one save each, differently."),
        settled(["Two entries of 12 changes each; Laptop's is the later, so all 12 songs take 2018 everywhere.",
                 "A8.11 names a listing by the song and the two entries: one per song, 12 in all. Whether they are "
                 "shown one per song or as one for the album is open."], hist0, s2, s1,
                say="Every computer ends with 2018 on all 12 songs."),
        listed([("Option A: a listing per song, choices for all at the heading", per_song)], s2,
               slug="listed-option-a-per-song", step="3 · Listed, Option A",
               say="Option A: twelve rows under one heading, each with its own choice, and the heading's icons choose "
                   "for all 12.", tip=((0, ("icon", "undo")), "Use Desktop's for all 12")),
        listed([("Option B: one listing for the album, as the two saves made it", album)], s2,
               slug="listed-option-b-album", step="4 · Listed, Option B",
               say="Option B: the two saves are shown as one listing for the album, one choice for all 12."),
        result(per_song, (0, ("icon", "undo")), None,
               H(("Year 2019 for 12 songs, Desktop's", "11:00", True)) + hist0, ch(s2, "all", setf("album", Year="2019")),
               s2, "5 · Choice: Desktop's for all 12", "Either option: Desktop's 2019 is written on all 12 songs "
               "everywhere, one change history entry; all 12 listings go.", "desktops-for-all",
               tip="Use Desktop's for all 12"),
        result(per_song, (0, (0, "2019")), [changed(rows12[1:], words="11 songs", icons=(
            ("check", "Keep the latest value for all 11"), ("undo", "Use Desktop's for all 11"))) | {"more": "…and 9 more"}],
               H(("Year 2019 for Tidewater, Desktop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("album", Year="2018 (2019 on Tidewater)")), s2, "6 · Option A: one song's choice",
               "Option A only: one song takes Desktop's 2019; the other 11 stay listed.", "option-a-one-song"),
        result(album, (0, (0, "Keep Laptop's")), None, H(("Kept Laptop's Year for 12 songs", "11:00", True)) + hist0,
               s2, s2, "7 · Choice: Keep Laptop's", "Keeping the value that won changes no file; the listing goes.",
               "keep-laptops"),
    ])


def c1f():
    s0 = st(F(SH, "A", Rating="4 stars"))
    s1 = ch(ch(s0, ["Desktop"], setf("A", Rating="5 stars")), ["Laptop"], setf("A", Rating="3 stars"))
    s2 = ch(s0, "all", setf("A", Rating="3 stars"))
    hist0 = H(("From Laptop: rating of 1 song", "10:06", False), ("From Desktop: rating of 1 song", "10:03", False))
    r20 = [changed([crow("Small Hours", "Rating", "3 stars", [("Desktop", "5 stars")], ("Keep", "5 stars"))])]
    named = [changed([crow("Small Hours", "Rating", "3 stars", [("Desktop", "5 stars")],
                           ("Keep Laptop's", "Keep Desktop's"), "Laptop")])]
    case("C1f", "A rating set two ways", [
        before([("Desktop", T0, "Rates Small Hours 5 stars"), ("Laptop", T1, "Rates Small Hours 3 stars")], s1, s0,
               say="Desktop and Laptop each rate the same song while apart, differently."),
        settled(["A rating is a field like another (R20.21: \"a rating too\"): the latest, Laptop's 3 stars, stands "
                 "everywhere, in ratings.json and, where ratings are written into files, in the file."], hist0, s2, s1,
                say="Every computer ends with Laptop's 3 stars."),
        listed([("Option: R20's words", r20), ("Option: named by computer", named)], s2,
               say="Studio-PC lists the rating with both values."),
        result(named, (0, (0, "Keep Laptop's")), None, H(("Kept Laptop's rating for Small Hours", "11:00", True)) + hist0,
               s2, s2, "4 · Choice: Keep Laptop's", "Nothing is written; the listing goes everywhere.", "keep-laptops"),
        result(named, (0, (0, "Keep Desktop's")), None, H(("Rating 5 stars for Small Hours, Desktop's", "11:00", True))
               + hist0, ch(s2, "all", setf("A", Rating="5 stars")), s2, "5 · Choice: Keep Desktop's",
               "5 stars is written everywhere; the listing goes.", "keep-desktops"),
    ])


# ------------------------------------------------------------------ C2: two different files at one path
GHL = GH + "01 Glass Harbor (Laptop).flac"
GHM = GH + "01 Glass Harbor (Media-PC).flac"
GHS = GH + "01 Glass Harbor (Studio-PC).flac"
GHD = GH + "01 Glass Harbor (Desktop).flac"


def tf_row(files, choices):
    return ("Glass Harbor", "Lumen Drift", [[(f, "text"), (f"  ·  {who}'s", "faint")] for f, who in files], choices)


def c2a():
    a, b = F(GHF, "A", Rip="CD"), F(GHF, "B", Rip="download")
    s0 = st()
    s1 = ch(ch(s0, ["Desktop"], add(a)), ["Laptop"], add(b))
    bl = F(GHL, "B", Rip="download")
    s2 = st(a, bl)
    files = [("01 Glass Harbor.flac", "Desktop"), ("01 Glass Harbor (Laptop).flac", "Laptop")]
    r20 = [two_files([tf_row(files, ("Keep this one", "Keep the other", "Keep both"))])]
    named = [two_files([tf_row(files, ("Keep Desktop's", "Keep Laptop's", "Keep both"))])]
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
        listed([("Option: R20's words", r20), ("Option: named by computer", named)], s2,
               say="Which file is \"this one\" isn't said by R20's words: here, the one under the plain name."),
        result(named, (0, (0, "Keep Desktop's")), None,
               H(("Kept Desktop's 01 Glass Harbor.flac", "11:00", True)) + hist0, keep_d, s2,
               "4 · Choice: Keep Desktop's", "Keep Desktop's (R20: Keep this one): Laptop's file goes to the trash on "
               "every computer, each its own trash; Desktop's stays.", "keep-desktops"),
        result(named, (0, (0, "Keep Laptop's")), None,
               H(("Kept Laptop's 01 Glass Harbor.flac", "11:00", True)) + hist0, keep_l_plain, s2,
               "5 · Choice: Keep Laptop's, Option A", "Option A: Desktop's file goes to every trash, and Laptop's takes "
               "the plain name back, everywhere.", "keep-laptops-option-a-plain-name"),
        result(named, (0, (0, "Keep Laptop's")), None,
               H(("Kept Laptop's 01 Glass Harbor (Laptop).flac", "11:00", True)) + hist0, keep_l_stay, s2,
               "6 · Choice: Keep Laptop's, Option B", "Option B: Desktop's file goes to every trash, and Laptop's keeps "
               "its \"(Laptop)\" name: R20 doesn't say it is renamed back.", "keep-laptops-option-b-stays"),
        result(named, (0, (0, "Keep both")), None, H(("Kept both files of Glass Harbor", "11:00", True)) + hist0,
               s2, s2, "7 · Choice: Keep both", "Both files stay as they are on every computer; the listing goes.",
               "keep-both"),
    ])


def c2b():
    a, b, c = F(GHF, "A", Rip="CD"), F(GHF, "B", Rip="download"), F(GHF, "C", Rip="vinyl")
    s0 = st()
    s1 = ch(ch(ch(s0, ["Desktop"], add(a)), ["Laptop"], add(b)), ["Media-PC"], add(c))
    s2 = st(a, F(GHL, "B", Rip="download"), F(GHM, "C", Rip="vinyl"))
    hist0 = H(("From Media-PC: 1 song added", "10:08", False), ("From Laptop: 1 song added", "10:06", False),
              ("From Desktop: 1 song added", "10:03", False))
    pairs = [two_files([
        tf_row([("01 Glass Harbor.flac", "Desktop"), ("01 Glass Harbor (Laptop).flac", "Laptop")],
               ("Keep Desktop's", "Keep Laptop's", "Keep both")),
        tf_row([("01 Glass Harbor.flac", "Desktop"), ("01 Glass Harbor (Media-PC).flac", "Media-PC")],
               ("Keep Desktop's", "Keep Media-PC's", "Keep both")),
        tf_row([("01 Glass Harbor (Laptop).flac", "Laptop"), ("01 Glass Harbor (Media-PC).flac", "Media-PC")],
               ("Keep Laptop's", "Keep Media-PC's", "Keep both"))], words="3 listings, 1 song")]
    files3 = [("01 Glass Harbor.flac", "Desktop"), ("01 Glass Harbor (Laptop).flac", "Laptop"),
              ("01 Glass Harbor (Media-PC).flac", "Media-PC")]
    one_r20 = [two_files([tf_row(files3, ("Keep this one", "Keep the second", "Keep the third", "Keep all"))],
                         head="Three files for one song")]
    one = [two_files([tf_row(files3, ("Keep Desktop's", "Keep Laptop's", "Keep Media-PC's", "Keep all"))],
                     head="Three files for one song")]
    case("C2b", "Three computers add three different files at one path", [
        before([("Desktop", T0, "Adds 01 Glass Harbor.flac (CD)"), ("Laptop", T1, "Adds 01 Glass Harbor.flac (download)"),
                ("Media-PC", T2, "Adds 01 Glass Harbor.flac (vinyl)")], s1, s0,
               say="Three computers each add a different file under one name, apart."),
        settled(["Taken two at a time, the later of each pair is renamed: Laptop's (Laptop), Media-PC's "
                 "(Media-PC); Desktop's, the earliest, keeps the name. Every order of applying gives this.",
                 "All three files are on every computer."], hist0, s2, s1,
                say="Every computer holds the three files, the two later ones renamed by their computers' names."),
        listed([("Option A: a listing per pair (A8.11 as written)", pairs)], s2, slug="listed-option-a-pairs",
               step="3 · Listed, Option A", say="Option A: three listings for one song, one per pair of files."),
        listed([("Option B, R20's words stretched to three", one_r20), ("Option B, named by computer", one)], s2,
               slug="listed-option-b-one", step="4 · Listed, Option B",
               say="Option B: one listing with all three files; R20's \"this one / the other\" has no word for a third."),
        result(one, (0, (0, "Keep Desktop's")), None, H(("Kept Desktop's 01 Glass Harbor.flac", "11:00", True)) + hist0,
               ch(s2, "all", tr("B"), tr("C")), s2, "5 · Choice: Keep Desktop's",
               "Option B: the other two go to the trash on every computer.", "keep-desktops"),
        result(one, (0, (0, "Keep Laptop's")), None, H(("Kept Laptop's 01 Glass Harbor.flac", "11:00", True)) + hist0,
               ch(s2, "all", tr("A"), tr("C"), mv("B", GHF)), s2, "6 · Choice: Keep Laptop's",
               "Option B: Desktop's and Media-PC's go to every trash; Laptop's takes the plain name (C2a's Option A "
               "for the name).", "keep-laptops"),
        result(one, (0, (0, "Keep Media-PC's")), None,
               H(("Kept Media-PC's 01 Glass Harbor.flac", "11:00", True)) + hist0,
               ch(s2, "all", tr("A"), tr("B"), mv("C", GHF)), s2, "7 · Choice: Keep Media-PC's",
               "Option B: the other two go to every trash; Media-PC's takes the plain name.", "keep-media-pcs"),
        result(one, (0, (0, "Keep all")), None, H(("Kept all three files of Glass Harbor", "11:00", True)) + hist0,
               s2, s2, "8 · Choice: Keep all", "All three stay; the listing goes.", "keep-all"),
        result(pairs, (0, (0, "Keep Desktop's")), [two_files([
            tf_row([("01 Glass Harbor.flac", "Desktop"), ("01 Glass Harbor (Media-PC).flac", "Media-PC")],
                   ("Keep Desktop's", "Keep Media-PC's", "Keep both"))])],
               H(("Kept Desktop's 01 Glass Harbor.flac", "11:00", True)) + hist0, ch(s2, "all", tr("B")), s2,
               "9 · Option A: one pair chosen", "Option A: choosing in the first pair trashes Laptop's file; the "
               "Desktop–Media-PC pair stays listed, and the Laptop–Media-PC pair is dropped, its file gone (open: "
               "dropped, or listed against what is left?).", "option-a-one-pair"),
    ])


def c2c():
    a, b, c = F(GHF, "A", Rip="CD"), F(GHF, "B", Rip="download"), F(GHF, "C", Rip="vinyl")
    s0 = st()
    s1 = ch(ch(ch(ch(s0, ["Desktop"], add(a)), ["Media-PC"], add(a)), ["Laptop"], add(b)), ["Studio-PC"], add(c))
    sa = st(a, F(GHL, "B", Rip="download"), F(GHS, "C", Rip="vinyl"))
    sb = st(c, F(GHL, "B", Rip="download"), F(GHM, "A", Rip="CD"))
    hist0 = H(("From Laptop: 1 song added", "10:06", False), ("From Media-PC: 1 song added", "10:05", False),
              ("From Desktop: 1 song added", "10:03", False))
    one_a = [two_files([tf_row([("01 Glass Harbor.flac", "Desktop and Media-PC"), ("01 Glass Harbor (Laptop).flac", "Laptop"),
                                ("01 Glass Harbor (Studio-PC).flac", "Studio-PC")],
                               ("Keep Desktop's", "Keep Laptop's", "Keep Studio-PC's", "Keep all"))],
                       head="Three files for one song")]
    one_b = [two_files([tf_row([("01 Glass Harbor.flac", "Studio-PC"), ("01 Glass Harbor (Laptop).flac", "Laptop"),
                                ("01 Glass Harbor (Media-PC).flac", "Desktop and Media-PC")],
                               ("Keep Studio-PC's", "Keep Laptop's", "Keep Media-PC's", "Keep all"))],
                       head="Three files for one song")]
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
        listed([("Option A", one_a)], sa, slug="listed-option-a", step="4 · Listed, Option A",
               say="Option A: one listing of three files, the CD rip named for both computers that added it."),
        listed([("Option B", one_b)], sb, slug="listed-option-b", step="5 · Listed, Option B",
               say="Option B: the same three files, but the vinyl rip under the plain name."),
        result(one_a, (0, (0, "Keep Desktop's")), None, H(("Kept the CD rip of Glass Harbor", "11:00", True)) + hist0,
               ch(sa, "all", tr("B"), tr("C")), sa, "6 · Option A: Keep Desktop's",
               "The CD rip stays under the name; Laptop's and Studio-PC's go to every trash.", "option-a-keep-desktops"),
        result(one_a, (0, (0, "Keep Studio-PC's")), None, H(("Kept Studio-PC's 01 Glass Harbor.flac", "11:00", True))
               + hist0, ch(sa, "all", tr("A"), tr("B"), mv("C", GHF)), sa, "7 · Option A: Keep Studio-PC's",
               "The CD rip and Laptop's go to every trash; Studio-PC's takes the plain name.", "option-a-keep-studio-pcs"),
        result(one_a, (0, (0, "Keep all")), None, H(("Kept all three files of Glass Harbor", "11:00", True)) + hist0,
               sa, sa, "8 · Option A: Keep all", "All three stay; the listing goes.", "option-a-keep-all"),
        result(one_b, (0, (0, "Keep Media-PC's")), None, H(("Kept the CD rip of Glass Harbor", "11:00", True)) + hist0,
               ch(sb, "all", tr("B"), tr("C"), mv("A", GHF)), sb, "9 · Option B: Keep Media-PC's",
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
    plain = [two_files([tf_row([("01 Glass Harbor.flac", "Desktop"), ("01 Glass Harbor (Laptop).flac", "Laptop")],
                               ("Keep Desktop's", "Keep Laptop's", "Keep both"))])]
    named = [two_files([("Glass Harbor", "Lumen Drift", [[("01 Glass Harbor.flac", "text"), ("  ·  Desktop's · Year 2019", "faint")],
                                                         [("01 Glass Harbor (Laptop).flac", "text"),
                                                          ("  ·  Laptop's · Year 2021, set on Media-PC", "faint")]],
                         ("Keep Desktop's", "Keep Laptop's", "Keep both"))])]
    seen = ch(s4, "all", tr("B"))
    # chosen before the edit reached Studio-PC: Studio-PC, and here Desktop and Laptop, trash Laptop's file as they
    # had it (2019) and get it back with Media-PC's edit; Media-PC, which made the edit, never trashes it
    unseen_s = ch(s3, ["Desktop", "Laptop", "Studio-PC"], tr("B"), add(F(GHL, "B", Rip="download", Year="2021")))
    deleted_on_s = [deleted([("Glass Harbor", "Lumen Drift", [[("01 Glass Harbor (Laptop).flac", "text"),
                                                               ("  ·  Year 2021, set on Media-PC", "faint")]],
                              ("Keep", "Move to trash"))], head="Deleted on Studio-PC, edited on Media-PC")]
    case("C2d", "Two files at one path, then one edited on a third computer", [
        before([("Desktop", T0, "Adds 01 Glass Harbor.flac (CD)"), ("Laptop", T1, "Adds 01 Glass Harbor.flac (download)")],
               s1, s0, say="C2a's start: two different files under one name."),
        settled(["As C2a: both kept, Laptop's renamed (Laptop) everywhere, and listed."], hist0[1:], s2, s1,
                say="Every computer holds both files; the listing waits for a choice."),
        event([("Media-PC", "10:30", "Edit tags on 01 Glass Harbor (Laptop).flac: Year 2021")], s3, s2,
              "3 · Then: Media-PC edits Laptop's file", "Before anyone chooses, Media-PC fixes the year of Laptop's file.",
              "media-pc-edits"),
        listed([("Studio-PC has the edit", named)], s4, slug="listed", step="4 · Listed",
               say="The edit reaches every computer; the listing shows Laptop's file with Media-PC's year."),
        result(named, (0, (0, "Keep Desktop's")), None,
               H(("Kept Desktop's 01 Glass Harbor.flac", "11:00", True)) + hist0, seen, s4,
               "5 · Choice: Keep Desktop's, the edit seen", "Studio-PC had the edit when it chose, so the trash comes "
               "after it: Laptop's file, edit and all, goes to every trash.", "keep-desktops-edit-seen"),
        result(plain, (0, (0, "Keep Desktop's")), deleted_on_s,
               H(("From Media-PC: tags of 1 song", "11:02", False), ("Kept Desktop's 01 Glass Harbor.flac", "11:00", True))
               + hist0[1:], unseen_s, s3, "6 · Choice: Keep Desktop's, the edit not yet seen",
               "Had Studio-PC chosen before the edit reached it, its trash and the edit would be made apart: the edit "
               "wins (C4): the file comes back with it, each trash keeping its copy, and a new listing asks.", "keep-desktops-edit-unseen"),
        result(named, (0, (0, "Keep Laptop's")), None,
               H(("Kept Laptop's 01 Glass Harbor.flac", "11:00", True)) + hist0, ch(s4, "all", tr("A"), mv("B", GHF)), s4,
               "7 · Choice: Keep Laptop's", "Desktop's file goes to every trash; Laptop's, with Media-PC's 2021, takes "
               "the plain name (C2a's Option A).", "keep-laptops"),
        result(named, (0, (0, "Keep both")), None, H(("Kept both files of Glass Harbor", "11:00", True)) + hist0,
               s4, s4, "8 · Choice: Keep both", "Both stay, the edit with Laptop's file.", "keep-both"),
    ])


# ------------------------------------------------------------------ C3: moved or renamed two ways
def mrow(now, now_by, others, choices):
    parts = [[(now, "text")] + ([(f"  ·  {now_by}'s, now", "faint")] if now_by else [])]
    for who, where in others:
        parts.append([(f"{who}'s  ", "faint"), (where, "muted")])
    return ("Small Hours", "Lumen Drift", parts, choices)


def c3a():
    s0 = st(F(SH, "A"))
    s1 = ch(ch(s0, ["Desktop"], mv("A", SINGLES)), ["Laptop"], mv("A", GH19))
    s2 = ch(s0, "all", mv("A", GH19))
    hist0 = H(("From Laptop: 1 song moved", "10:06", False), ("From Desktop: 1 song moved", "10:03", False))
    r20 = [moved([mrow("Lumen Drift/Glass Harbor (2019)/", None, [("Desktop", "Lumen Drift/Singles/")], ("Keep", "Use the other place"))])]
    named = [moved([mrow("Lumen Drift/Glass Harbor (2019)/", "Laptop", [("Desktop", "Lumen Drift/Singles/")],
                         ("Keep Laptop's", "Keep Desktop's"))])]
    case("C3a", "Moved two ways on two computers", [
        before([("Desktop", T0, "Moves Small Hours to Lumen Drift/Singles/"),
                ("Laptop", T1, "Moves Small Hours to Lumen Drift/Glass Harbor (2019)/")], s1, s0,
               say="Desktop and Laptop each move the same song to a different folder, apart."),
        settled(["Moved two ways: the latest move, Laptop's, stands everywhere; Desktop moves its file again, from "
                 "Singles to Laptop's folder."], hist0, s2, s1,
                say="Every computer ends with the song in Laptop's folder."),
        listed([("Option: R20's words", r20), ("Option: named by computer", named)], s2,
               say="Studio-PC lists both places."),
        result(named, (0, (0, "Keep Laptop's")), None, H(("Kept Laptop's place for Small Hours", "11:00", True)) + hist0,
               s2, s2, "4 · Choice: Keep Laptop's", "Keep Laptop's (R20: Keep): nothing moves; the listing goes.",
               "keep-laptops"),
        result(named, (0, (0, "Keep Desktop's")), None,
               H(("Moved Small Hours to Desktop's place", "11:00", True)) + hist0, ch(s2, "all", mv("A", SINGLES)), s2,
               "5 · Choice: Keep Desktop's", "Keep Desktop's (R20: Use the other place): the song moves to Singles on "
               "every computer.", "keep-desktops"),
    ])


def c3b():
    s0 = st(F(SH, "A"))
    s1 = ch(ch(ch(s0, ["Desktop"], mv("A", SINGLES)), ["Laptop"], mv("A", GH19)), ["Media-PC"], mv("A", FAV))
    s2 = ch(s0, "all", mv("A", FAV))
    hist0 = H(("From Media-PC: 1 song moved", "10:08", False), ("From Laptop: 1 song moved", "10:06", False),
              ("From Desktop: 1 song moved", "10:03", False))
    pairs = [moved([mrow("Lumen Drift/Glass Harbor (2019)/", None, [("Desktop", "Lumen Drift/Singles/")],
                         ("Keep", "Use the other place")),
                    mrow("Favourites/", None, [("Desktop", "Lumen Drift/Singles/")], ("Keep", "Use the other place")),
                    mrow("Favourites/", None, [("Laptop", "Lumen Drift/Glass Harbor (2019)/")],
                         ("Keep", "Use the other place"))], words="3 listings, 1 song")]
    one = [moved([mrow("Favourites/", "Media-PC", [("Desktop", "Lumen Drift/Singles/"),
                                                   ("Laptop", "Lumen Drift/Glass Harbor (2019)/")],
                       ("Keep Media-PC's", "Keep Desktop's", "Keep Laptop's"))], head="Moved on three computers")]
    case("C3b", "Moved three ways on three computers", [
        before([("Desktop", T0, "Moves Small Hours to Lumen Drift/Singles/"),
                ("Laptop", T1, "Moves it to Lumen Drift/Glass Harbor (2019)/"), ("Media-PC", T2, "Moves it to Favourites/")],
               s1, s0, say="Three computers move the same song to three places, apart."),
        settled(["The latest move, Media-PC's, stands on every computer, whatever order the moves arrive in."],
                hist0, s2, s1, say="Every computer ends with the song in Favourites."),
        listed([("Option A: a listing per pair (A8.11 as written)", pairs)], s2, slug="listed-option-a-pairs",
               step="3 · Listed, Option A",
               say="Option A: three listings; in the first, \"Keep\" keeps a place the song is no longer in."),
        listed([("Option B: one listing, every place", one)], s2, slug="listed-option-b-one",
               step="4 · Listed, Option B", say="Option B: one listing with the three places and whose each is."),
        result(one, (0, (0, "Keep Media-PC's")), None,
               H(("Kept Media-PC's place for Small Hours", "11:00", True)) + hist0, s2, s2,
               "5 · Choice: Keep Media-PC's", "Nothing moves; the listing goes.", "keep-media-pcs"),
        result(one, (0, (0, "Keep Desktop's")), None,
               H(("Moved Small Hours to Desktop's place", "11:00", True)) + hist0, ch(s2, "all", mv("A", SINGLES)), s2,
               "6 · Choice: Keep Desktop's", "The song moves to Singles everywhere.", "keep-desktops"),
        result(one, (0, (0, "Keep Laptop's")), None,
               H(("Moved Small Hours to Laptop's place", "11:00", True)) + hist0, ch(s2, "all", mv("A", GH19)), s2,
               "7 · Choice: Keep Laptop's", "The song moves to Glass Harbor (2019) everywhere.", "keep-laptops"),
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
    la = [two_files([("Small Hours", "Lumen Drift", [[("Singles/Small Hours.flac", "text"), ("  ·  Desktop's, moved here", "faint")],
                                                     [("Singles/Small Hours (Laptop).flac", "text"), ("  ·  Laptop's, added", "faint")]],
                      ("Keep Desktop's", "Keep Laptop's", "Keep both"))])]
    lb = [two_files([("Small Hours", "Lumen Drift", [[("Singles/Small Hours (Desktop).flac", "text"),
                                                      ("  ·  Desktop's, moved here", "faint")],
                                                     [("Singles/Small Hours.flac", "text"), ("  ·  Laptop's, added", "faint")]],
                      ("Keep Desktop's", "Keep Laptop's", "Keep both"))])]
    lc = [moved([("Small Hours", "Lumen Drift", [[("Glass Harbor/03 Small Hours.flac", "text"), ("  ·  where it was", "faint")],
                                                 [("Desktop's move to Singles/Small Hours.flac wasn't done: ", "faint"),
                                                  ("Laptop's file is there", "warn")]],
                  ("Keep", "Keep both, mine renamed"))], head="Couldn't move: the name is taken")]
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
                step="4 · Settled, Option C", say="Option C: Desktop's move is undone everywhere; a listing says why."),
        listed([("Option A", la)], sa, slug="listed-option-a", step="5 · Listed, Option A",
               say="Option A: listed as two files for one song."),
        listed([("Option B", lb)], sb, slug="listed-option-b", step="6 · Listed, Option B",
               say="Option B: listed as two files, the moved one renamed."),
        listed([("Option C", lc)], sc, slug="listed-option-c", step="7 · Listed, Option C",
               say="Option C: listed as a move that couldn't be made (a new kind of listing)."),
        result(la, (0, (0, "Keep Desktop's")), None, H(("Kept Desktop's Singles/Small Hours.flac", "11:00", True)) + hist0,
               ch(sa, "all", tr("B")), sa, "8 · Option A: Keep Desktop's",
               "Laptop's single edit goes to every trash; the moved song stays in Singles.", "option-a-keep-desktops"),
        result(la, (0, (0, "Keep Laptop's")), None, H(("Kept Laptop's Singles/Small Hours.flac", "11:00", True)) + hist0,
               ch(sa, "all", tr("A"), mv("B", SINGLES)), sa, "9 · Option A: Keep Laptop's",
               "The album version goes to every trash (it is gone from the album too); the single takes the name.",
               "option-a-keep-laptops"),
        result(la, (0, (0, "Keep both")), None, H(("Kept both files of Small Hours", "11:00", True)) + hist0,
               sa, sa, "10 · Option A: Keep both", "Both stay in Singles; the listing goes.", "option-a-keep-both"),
    ])


# ------------------------------------------------------------------ C4: moved to the trash on one, changed on another
def drow(lines_, choices=("Keep", "Move to trash")):
    return ("Small Hours", "Lumen Drift", lines_, choices)


def c4a():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(s0, ["Desktop"], tr("A")), ["Laptop"], setf("A", Year="2018"))
    s2 = ch(s0, ["Laptop", "Media-PC", "Studio-PC"], setf("A", Year="2018"))
    s2 = ch(s2, ["Desktop"], tr("A"), add(F(SH, "A", Year="2018")))
    hist0 = H(("From Laptop: tags of 1 song", "10:06", False), ("From Desktop: 1 song to the trash", "10:03", False))
    ls = [deleted([drow([[("Laptop's change  ", "faint"), ("Year 2018", "text")]])])]
    named = [deleted([drow([[("Laptop's change  ", "faint"), ("Year 2018", "text")]], ("Keep Laptop's edit", "Move to trash"))])]
    s_tr = ch(s2, "all", tr("A", SH))
    case("C4a", "Moved to the trash on one, edited on another", [
        before([("Desktop", T0, "Move to trash: Small Hours"), ("Laptop", T1, "Edit tags: Year 2020 → 2018")], s1, s0,
               say="Desktop moves Small Hours to its trash while Laptop fixes its year, apart."),
        settled(["The change wins over the trash, whatever the times: the song stays, with 2018, and goes back to "
                 "Desktop, which receives it again (Principle 5).", "Desktop's own trash keeps the copy it threw away."],
                hist0, s2, s1, say="The song stays everywhere with Laptop's year; Desktop gets it back, and its trash keeps "
                "the old copy."),
        listed([("Option: R20's words", ls), ("Option: naming the edit", named)], s2,
               say="Studio-PC lists it: Keep, or Move to trash everywhere."),
        result(ls, (0, (0, "Keep")), None, H(("Kept Small Hours, deleted on Desktop", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: Keep", "The song stays with the edit; the listing goes.", "keep"),
        result(ls, (0, (0, "Move to trash")), None, H(("Small Hours to the trash, every computer", "11:00", True)) + hist0,
               s_tr, s2, "5 · Choice: Move to trash", "Each computer moves the song, edit and all, to its own trash; "
               "Desktop's trash then holds both copies.", "move-to-trash"),
    ])


def c4b():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(ch(s0, ["Desktop"], tr("A")), ["Laptop"], setf("A", Year="2018")), ["Media-PC"], setf("A", Year="2017"))
    s2 = ch(s0, ["Laptop", "Media-PC", "Studio-PC"], setf("A", Year="2017"))
    s2 = ch(s2, ["Desktop"], tr("A"), add(F(SH, "A", Year="2017")))
    hist0 = H(("From Media-PC: tags of 1 song", "10:08", False), ("From Laptop: tags of 1 song", "10:06", False),
              ("From Desktop: 1 song to the trash", "10:03", False))
    pairs = [deleted([drow([[("Laptop's change  ", "faint"), ("Year 2018", "text")]])]),
             deleted([drow([[("Media-PC's change  ", "faint"), ("Year 2017", "text")]])],
                     head="Deleted on Desktop, edited on Media-PC"),
             changed([crow("Small Hours", Y, "2017", [("Laptop", "2018")], ("Keep", "2018"))])]
    one = [deleted([drow([[("Year ", "faint"), ("2017", "text"), (" (Media-PC's, now)", "faint"),
                           ("  ·  Laptop's 2018", "muted")]], ("Keep Media-PC's", "Keep Laptop's", "Move to trash"))],
                   head="Deleted on Desktop, edited on Laptop and Media-PC")]
    case("C4b", "Trash on one, conflicting edits on two others", [
        before([("Desktop", T0, "Move to trash: Small Hours"), ("Laptop", T1, "Edit tags: Year 2018"),
                ("Media-PC", T2, "Edit tags: Year 2017")], s1, s0,
               say="Desktop trashes the song while Laptop and Media-PC set its year differently, all apart."),
        settled(["Each edit wins over the trash; between the edits the latest, Media-PC's 2017, stands. The song goes "
                 "back to Desktop with 2017; Desktop's trash keeps its old copy."], hist0, s2, s1,
                say="The song stays everywhere with Media-PC's 2017; Desktop gets it back."),
        listed([("Option A: a listing per pair (A8.11 as written)", pairs)], s2, slug="listed-option-a-pairs",
               step="3 · Listed, Option A", say="Option A: three listings for one song: two trash-against-edit and one "
               "edit-against-edit."),
        listed([("Option B: one listing for the song", one)], s2, slug="listed-option-b-one",
               step="4 · Listed, Option B", say="Option B: one listing with the trash and both edits."),
        result(one, (0, (0, "Keep Media-PC's")), None, H(("Kept Small Hours with Media-PC's Year", "11:00", True)) + hist0,
               s2, s2, "5 · Option B: Keep Media-PC's", "Nothing is written; the listing goes.", "option-b-keep-media-pcs"),
        result(one, (0, (0, "Keep Laptop's")), None, H(("Year 2018 for Small Hours, Laptop's", "11:00", True)) + hist0,
               ch(s2, "all", setf("A", SH, Year="2018")), s2, "6 · Option B: Keep Laptop's",
               "2018 is written everywhere; the song stays.", "option-b-keep-laptops"),
        result(one, (0, (0, "Move to trash")), None, H(("Small Hours to the trash, every computer", "11:00", True)) + hist0,
               ch(s2, "all", tr("A", SH)), s2, "7 · Option B: Move to trash",
               "The song goes to every computer's trash, as Desktop first wanted.", "option-b-move-to-trash"),
        result(pairs, (0, (0, "Move to trash")), None, H(("Small Hours to the trash, every computer", "11:00", True))
               + hist0, ch(s2, "all", tr("A", SH)), s2, "8 · Option A: Move to trash in one listing",
               "Option A: a trash made after both edits settles all three listings (open: or do the other two stay, "
               "about a song now in every trash?).", "option-a-move-to-trash"),
    ])


def c4c():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(ch(s0, ["Desktop"], tr("A")), ["Media-PC"], tr("A")), ["Laptop"], setf("A", Year="2018"))
    s2 = ch(s0, ["Laptop", "Studio-PC"], setf("A", Year="2018"))
    s2 = ch(s2, ["Desktop", "Media-PC"], tr("A"), add(F(SH, "A", Year="2018")))
    hist0 = H(("From Laptop: tags of 1 song", "10:06", False), ("From Media-PC: 1 song to the trash", "10:05", False),
              ("From Desktop: 1 song to the trash", "10:03", False))
    pairs = [deleted([drow([[("Laptop's change  ", "faint"), ("Year 2018", "text")]])]),
             deleted([drow([[("Laptop's change  ", "faint"), ("Year 2018", "text")]])],
                     head="Deleted on Media-PC, edited on Laptop")]
    one = [deleted([drow([[("Laptop's change  ", "faint"), ("Year 2018", "text")]])],
                   head="Deleted on Desktop and Media-PC, edited on Laptop")]
    case("C4c", "Trash on two computers, an edit on a third", [
        before([("Desktop", T0, "Move to trash: Small Hours"), ("Media-PC", T4, "Move to trash: Small Hours"),
                ("Laptop", T1, "Edit tags: Year 2018")], s1, s0,
               say="Desktop and Media-PC both trash the song while Laptop edits it, apart."),
        settled(["The edit wins over each trash: the song stays with 2018 and goes back to both Desktop and Media-PC; "
                 "each trash keeps the copy thrown away."], hist0, s2, s1,
                say="The song stays everywhere; both computers that trashed it get it back."),
        listed([("Option A: a listing per pair (A8.11 as written)", pairs)], s2, slug="listed-option-a-pairs",
               step="3 · Listed, Option A", say="Option A: two listings, one per trash."),
        listed([("Option B: one listing naming both", one)], s2, slug="listed-option-b-one",
               step="4 · Listed, Option B", say="Option B: one listing naming both computers that trashed it."),
        result(one, (0, (0, "Keep")), None, H(("Kept Small Hours, deleted on 2 computers", "11:00", True)) + hist0,
               s2, s2, "5 · Choice: Keep", "The song stays; the listing (or both, Option A) goes.", "keep"),
        result(one, (0, (0, "Move to trash")), None,
               H(("Small Hours to the trash, every computer", "11:00", True)) + hist0, ch(s2, "all", tr("A", SH)), s2,
               "6 · Choice: Move to trash", "Every computer's trash gets the song; Desktop's and Media-PC's then hold "
               "two copies each.", "move-to-trash"),
        result(pairs, (0, (0, "Keep")), [pairs[1]], H(("Kept Small Hours, deleted on Desktop", "11:00", True)) + hist0,
               s2, s2, "7 · Option A: Keep in one listing", "Option A: Keep settles its own pair only (no file "
               "changes, so nothing later settles the other): Media-PC's listing stays.", "option-a-keep-one"),
    ])


def c4d():
    s0 = st(F(SH, "A"))
    s1 = ch(ch(s0, ["Desktop"], tr("A")), ["Laptop"], mv("A", SINGLES))
    s2 = ch(s0, ["Laptop", "Media-PC", "Studio-PC"], mv("A", SINGLES))
    s2 = ch(s2, ["Desktop"], tr("A"), add(F(SINGLES, "A")))
    hist0 = H(("From Laptop: 1 song moved", "10:06", False), ("From Desktop: 1 song to the trash", "10:03", False))
    ls = [deleted([drow([[("Laptop's change  ", "faint"), ("Moved to Lumen Drift/Singles/", "text")]])])]
    moved_word = [deleted([drow([[("Moved to  ", "faint"), ("Lumen Drift/Singles/", "text")]])],
                          head="Deleted on Desktop, moved on Laptop")]
    case("C4d", "Moved to the trash on one, moved on another", [
        before([("Desktop", T0, "Move to trash: Small Hours"), ("Laptop", T1, "Moves Small Hours to Lumen Drift/Singles/")],
               s1, s0, say="Desktop trashes the song while Laptop moves it."),
        settled(["A move is a change of the song, so it wins over the trash: the song stays, in Singles, and goes back "
                 "to Desktop there; Desktop's trash keeps its copy."], hist0, s2, s1,
                say="The song stays everywhere in Laptop's new place."),
        listed([("Option: R20's heading, \"edited\"", ls), ("Option: the heading says \"moved\"", moved_word)], s2,
               say="R20's heading says \"edited\"; for a move it could say \"moved\"."),
        result(ls, (0, (0, "Keep")), None, H(("Kept Small Hours, deleted on Desktop", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: Keep", "The song stays in Singles; the listing goes.", "keep"),
        result(ls, (0, (0, "Move to trash")), None, H(("Small Hours to the trash, every computer", "11:00", True)) + hist0,
               ch(s2, "all", tr("A", SINGLES)), s2, "5 · Choice: Move to trash",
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
    ls = [deleted([drow([[("Laptop's change  ", "faint"), ("Its audio replaced: a FLAC rip", "text")]])])]
    case("C4e", "Moved to the trash on one, its audio replaced on another", [
        before([("Desktop", T0, "Move to trash: Small Hours"), ("Laptop", T1, "Replaces Small Hours with a better rip")],
               s1, s0, say="Desktop trashes the song while Laptop replaces its audio with a better rip, which puts the "
               "old file in Laptop's trash."),
        settled(["The replacement is a change and wins over the trash: the new file goes to every computer, Desktop "
                 "too; each other computer moves its old file to its trash (R20.15)."], hist0, s2, s1,
                say="Every computer ends with the FLAC rip; every trash has the old MP3."),
        listed([("Listed", ls)], s2, say="Studio-PC lists it: Keep, or Move to trash everywhere."),
        result(ls, (0, (0, "Keep")), None, H(("Kept Small Hours, deleted on Desktop", "11:00", True)) + hist0, s2, s2,
               "4 · Choice: Keep", "The FLAC rip stays; the listing goes.", "keep"),
        result(ls, (0, (0, "Move to trash")), None, H(("Small Hours to the trash, every computer", "11:00", True)) + hist0,
               ch(s2, "all", tr("B")), s2, "5 · Choice: Move to trash",
               "The FLAC rip goes to every trash too; each trash then holds both rips.", "move-to-trash"),
    ])


# ------------------------------------------------------------------ C5: combinations and timing
def c5a():
    s0 = st(F(SH, "A", Year="2020"))
    s1 = ch(ch(s0, ["Desktop"], setf("A", Year="2019"), mv("A", SINGLES)), ["Laptop"], setf("A", Year="2018"),
            mv("A", GH19))
    s2 = ch(s0, "all", setf("A", Year="2018"), mv("A", GH19))
    hist0 = H(("From Laptop: tags of 1 song, 1 moved", "10:07", False), ("From Desktop: tags of 1 song, 1 moved", "10:04", False))
    yr = changed([crow("Small Hours", Y, "2018", [("Desktop", "2019")], ("Keep Laptop's", "Keep Desktop's"), "Laptop")])
    pl = moved([mrow("Lumen Drift/Glass Harbor (2019)/", "Laptop", [("Desktop", "Lumen Drift/Singles/")],
                     ("Keep Laptop's", "Keep Desktop's"))])
    sy = ch(s2, "all", setf("A", Year="2019"))
    sp = ch(s2, "all", mv("A", SINGLES))
    sboth = ch(sy, "all", mv("A", SINGLES))
    case("C5a", "One song changed and moved two ways at once", [
        before([("Desktop", T0, "Edit tags: Year 2019"), ("Desktop", T3, "Moves Small Hours to Lumen Drift/Singles/"),
                ("Laptop", T1, "Edit tags: Year 2018"), ("Laptop", "10:06", "Moves it to Glass Harbor (2019)/")], s1, s0,
               say="Desktop and Laptop each change the year and move the song, differently."),
        settled(["Two conflicts, each settled on its own: Laptop's year and Laptop's place, both the later."], hist0,
                s2, s1, say="Every computer ends with Laptop's year, in Laptop's folder."),
        listed([("Two listings for one song", [yr, pl])], s2, say="Two listings name the same song; each is chosen "
               "apart, in either order."),
        result([yr, pl], (0, (0, "Keep Desktop's")), [pl], H(("Year 2019 for Small Hours, Desktop's", "11:00", True))
               + hist0, sy, s2, "4 · Order 1: the year first", "Desktop's 2019 is written everywhere; the place stays "
               "listed.", "order-1-year-first"),
        result([pl], (0, (0, "Keep Desktop's")), None,
               H(("Moved Small Hours to Desktop's place", "11:01", True), ("Year 2019 for Small Hours, Desktop's", "11:00", False))
               + hist0, sboth, sy, "5 · Order 1: then the place", "The song moves to Singles everywhere; nothing is left "
               "to settle.", "order-1-then-place"),
        result([yr, pl], (1, (0, "Keep Desktop's")), [yr], H(("Moved Small Hours to Desktop's place", "11:00", True))
               + hist0, sp, s2, "6 · Order 2: the place first", "The song moves to Singles everywhere; the year stays "
               "listed.", "order-2-place-first"),
        result([yr], (0, (0, "Keep Desktop's")), None,
               H(("Year 2019 for Small Hours, Desktop's", "11:01", True), ("Moved Small Hours to Desktop's place", "11:00", False))
               + hist0, sboth, sp, "7 · Order 2: then the year", "The same end as Order 1: 2019, in Singles.",
               "order-2-then-year"),
    ])


def c5b():
    s0 = st(F(SH, "A", Year="2018"))
    yr = lambda by=None: changed([crow("Small Hours", Y, "2018", [("Desktop", "2019")],  # noqa: E731
                                       ("Keep Laptop's", "Keep Desktop's"), "Laptop")])
    s_apart = ch(s0, ["Media-PC"], off())
    s1 = ch(ch(s_apart, ["Desktop", "Laptop", "Studio-PC"], setf("A", Year="2019")), [], )
    s2 = ch(s1, ["Media-PC"], setf("A", Year="2018"))
    s3 = ch(s2, "all", off(False), setf("A", Year="2018"))
    again = [changed([crow("Small Hours", Y, "2018", [("Studio-PC", "2019")], ("Keep Media-PC's", "Keep Studio-PC's"),
                           "Media-PC")])]
    again_r20 = [changed([crow("Small Hours", Y, "2018", [("Studio-PC", "2019")], ("Keep", "2019"))])]
    hist1 = H(("Year 2019 for Small Hours, Desktop's", "11:00", False), ("From Laptop: tags of 1 song", "10:06", False))
    case("C5b", "One listing settled two ways on two computers while apart", [
        listed([("C1a's listing, on every computer", [yr()])], s_apart, step="1 · Before: listed",
               say="C1a's listing (Laptop's 2018 won, Desktop's 2019 listed) is on every computer; Media-PC is away "
               "from the others."),
        result([yr()], (0, (0, "Keep Desktop's")), None, hist1, s1, s_apart, "2 · Apart: Studio-PC keeps Desktop's",
               "Studio-PC chooses Desktop's 2019; Desktop and Laptop get it; Media-PC, away, doesn't.",
               "studio-pc-keeps-desktops"),
        result([yr()], (0, (0, "Keep Laptop's")), None,
               H(("Kept Laptop's Year for Small Hours", "11:03", True), ("From Laptop: tags of 1 song", "10:06", False)),
               s2, s1, "3 · Apart: Media-PC keeps Laptop's", "Media-PC, still away, chooses Laptop's 2018 at 11:03.",
               "media-pc-keeps-laptops", screen="Media-PC"),
        settled(["The two choices were made apart: two changes of Year. The latest, Media-PC's (11:03), stands: 2018 "
                 "everywhere, and Desktop, Laptop and Studio-PC go back from 2019.", "R20.23: the later choice wins, "
                 "and it is listed again as \"Changed on two computers\"."],
                H(("From Media-PC: tags of 1 song", "11:20", False)) + hist1, s3, s2, step="4 · Settled automatically",
                say="When Media-PC is back, its later choice, 2018, stands everywhere."),
        listed([("Option: R20's words", again_r20), ("Option: named by computer", again)], s3, step="5 · Listed again",
               say="Listed again: now between the two choices, Studio-PC's 2019 and Media-PC's 2018."),
        result(again, (0, (0, "Keep Media-PC's")), None,
               H(("Kept Media-PC's Year for Small Hours", "11:30", True), ("From Media-PC: tags of 1 song", "11:20", False))
               + hist1, s3, s3, "6 · Choice: Keep Media-PC's", "Nothing is written; the listing goes.", "keep-media-pcs"),
        result(again, (0, (0, "Keep Studio-PC's")), None,
               H(("Year 2019 for Small Hours, Studio-PC's", "11:30", True), ("From Media-PC: tags of 1 song", "11:20", False))
               + hist1, ch(s3, "all", setf("A", Year="2019")), s3, "7 · Choice: Keep Studio-PC's",
               "2019 is written everywhere; the listing goes.", "keep-studio-pcs"),
    ])


def c5c():
    s0 = ch(st(F(SH, "A", Year="2018")), ["Media-PC"], off())
    yr = changed([crow("Small Hours", Y, "2018", [("Desktop", "2019")], ("Keep Laptop's", "Keep Desktop's"), "Laptop")])
    s1 = ch(s0, ["Desktop", "Laptop", "Studio-PC"], setf("A", Year="2019"))
    s2 = ch(s1, ["Media-PC"], setf("A", Year="2017"))
    s3 = ch(s2, "all", off(False), setf("A", Year="2017"))
    again = [changed([crow("Small Hours", Y, "2017", [("Studio-PC", "2019")], ("Keep Media-PC's", "Keep Studio-PC's"),
                           "Media-PC")])]
    hist1 = H(("Year 2019 for Small Hours, Desktop's", "11:00", False), ("From Laptop: tags of 1 song", "10:06", False))
    case("C5c", "A listing settled while one computer is away with its own edit", [
        listed([("C1a's listing", [yr])], s0, step="1 · Before: listed",
               say="C1a's listing on Studio-PC; Media-PC went away after getting Laptop's 2018."),
        result([yr], (0, (0, "Keep Desktop's")), None, hist1, s1, s0, "2 · Choice while Media-PC is away",
               "Studio-PC chooses Desktop's 2019 at 11:00; the computers it can reach get it.", "keep-desktops-while-away"),
        event([("Media-PC", "11:05", "Edit tags: Year 2017 (away, not having seen the choice)")], s2, s1,
              "3 · Meanwhile, on Media-PC", "Media-PC, still away, sets the year to 2017 at 11:05.", "media-pc-edits",
              screen="Media-PC"),
        settled(["Media-PC's edit and Studio-PC's choice were made apart: two changes of Year. The latest, Media-PC's "
                 "11:05, stands: 2017 everywhere, the choice of 2019 overruled."],
                H(("From Media-PC: tags of 1 song", "11:20", False)) + hist1, s3, s2, step="4 · Settled automatically",
                say="When Media-PC is back, its later edit, 2017, stands everywhere; Studio-PC's choice is listed against it."),
        listed([("Listed again", again)], s3, step="5 · Listed",
               say="Changed on two computers: Media-PC's 2017 now, Studio-PC's chosen 2019 as the other value."),
        result(again, (0, (0, "Keep Media-PC's")), None,
               H(("Kept Media-PC's Year for Small Hours", "11:30", True), ("From Media-PC: tags of 1 song", "11:20", False))
               + hist1, s3, s3, "6 · Choice: Keep Media-PC's", "2017 stays; the listing goes.", "keep-media-pcs"),
        result(again, (0, (0, "Keep Studio-PC's")), None,
               H(("Year 2019 for Small Hours, Studio-PC's", "11:30", True), ("From Media-PC: tags of 1 song", "11:20", False))
               + hist1, ch(s3, "all", setf("A", Year="2019")), s3, "7 · Choice: Keep Studio-PC's",
               "2019 is written everywhere again; the listing goes.", "keep-studio-pcs"),
    ])


# ------------------------------------------------------------------ C6: the first pairing's differences
SF = GH + "04 Signal Fires.flac"
TW = GH + "01 Tidewater.flac"
TW_L = "Lumen Drift - Glass Harbor/01 Tidewater.flac"
NT = "Lumen Drift/Tide Tables/02 Neap Tide.flac"
NT_L = "Lumen Drift/Tide Tables (2022)/02 Neap Tide.flac"


def diff_listing(short=True, chosen=(), title_done=False):
    def v(t):
        return (t, "text")
    rows = [
        ("Signal Fires", "Lumen Drift", [[("Year  ", "faint"), v("Desktop's 2019"), ("  ·  ", "faint"), v("Laptop's 2021")]],
         ("Desktop's", "Laptop's")),
        ("Tidewater", "Lumen Drift", [[("Place  ", "faint"), v("Desktop's Lumen Drift/Glass Harbor/")],
                                      [("            ", "faint"), v("Laptop's Lumen Drift - Glass Harbor/")]],
         ("Desktop's", "Laptop's")),
        ("Neap Tide", "Lumen Drift", [[("Title  ", "faint"), v("Desktop's Neap Tide"), ("  ·  ", "faint"), v("Laptop's Neap tide")],
                                      [("Place  ", "faint"), v("Desktop's Tide Tables/"), ("  ·  ", "faint"),
                                       v("Laptop's Tide Tables (2022)/")]],
         ("Desktop's", "Laptop's", "Desktop's Title", "Laptop's Place"))]
    if title_done:   # Neap Tide's title settled: only its place is left
        rows[2] = ("Neap Tide", "Lumen Drift", rows[2][2][1:], ("Desktop's", "Laptop's"))
    rows = [r for r in rows if r[0] not in chosen]
    icons = (("folder", "Use Desktop's for all 3"), ("computer", "Use Laptop's for all 3")) if short else ()
    head = "Differs between Desktop and Laptop"
    L = {"head": head, "words": f"{len(rows)} songs", "rows": rows, "icons": icons}
    return L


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
    short = [diff_listing(True)]

    def both(fn):
        return ch(s1, ["Desktop", "Laptop"], fn)
    sy = both(setf("S", Year="2021"))
    sd = ch(ch(s1, ["Laptop"], setf("S", Year="2019"), mv("T", TW), setf("N", Title="Neap Tide"), mv("N", NT)), [])
    sl = ch(ch(s1, ["Desktop"], setf("S", Year="2021"), mv("T", TW_L), setf("N", Title="Neap tide"), mv("N", NT_L)), [])
    hist = H(("Year 2021 for Signal Fires, Laptop's", "11:00", True))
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
        listed([("Option A: short buttons, the tooltip says \"for all\"", short)], s1, slug="listed-option-a-short",
               step="3 · Listed, Option A", screen="Laptop", tip=((0, ("icon", "folder")), "Use Desktop's for all 3"),
               say="Option A: icon buttons for all at the heading, the tooltip \"Use Desktop's for all 3\" (L41 draws "
                   "them as short text buttons)."),
        listed([("Option B: the long labels", [diff_listing(False)])], s1, slug="listed-option-b-long",
               step="4 · Listed, Option B", screen="Laptop",
               say="Option B: R20's long labels as the heading's buttons; shown under the listing, as they don't fit its "
                   "heading.") | {"app": ("listed", [("Option B: the long labels", [diff_listing(False)])], None),
                                  "extra": ("Use Desktop's for all 3", "Use Laptop's for all 3")},
        result(short, (0, (0, "Laptop's")), [diff_listing(True, chosen=("Signal Fires",))], hist,
               sy, s1, "5 · Per song: Signal Fires, Laptop's", "Signal Fires takes Laptop's 2021 on Desktop too, and "
               "syncs from now on.", "per-song-signal-fires-laptops", screen="Laptop"),
        result(short, (0, (2, "Desktop's Title")), [diff_listing(True, title_done=True)],
               H(("Title Neap Tide for Neap Tide, Desktop's", "11:00", True)), both(setf("N", Title="Neap Tide")), s1,
               "6 · Per field: Neap Tide's title", "Only the title is settled, Desktop's \"Neap Tide\"; its place still "
               "differs and stays listed, its row now only Place.", "per-field-neap-tide-title", screen="Laptop"),
        result(short, (0, ("icon", "folder")), None, H(("Desktop's for 3 songs", "11:00", True)), sd, s1,
               "7 · For all: Desktop's", "Laptop takes Desktop's values and places for all three: its files are "
               "retagged and moved; nothing goes to a trash.", "for-all-desktops", screen="Laptop",
               tip="Use Desktop's for all 3"),
        result(short, (0, ("icon", "computer")), None, H(("Laptop's for 3 songs", "11:00", True)), sl, s1,
               "8 · For all: Laptop's", "Desktop takes Laptop's values and places for all three.", "for-all-laptops",
               screen="Laptop", tip="Use Laptop's for all 3"),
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

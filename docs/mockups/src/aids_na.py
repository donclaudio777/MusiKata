"""Draws the decision aids on how Needs attention's library problems and Sync's grid work together,
and how large lists behave, as labelled frames NA-1 to NA-7.

    python docs/mockups/src/aids_na.py [frame-filter ...]

Aids for the owner's decisions on #176, not the app's mockups: render.py's screens are untouched,
and the frames go to docs/mockups/aids/, indexed by its README. Each frame is a caption band (its id,
its step, one sentence), and under it the whole app window on Laptop, drawn with render.py's parts:
the library's problems as headings with their songs (R2.8), Sync's problems as a grid, a row each,
whose row opens the sync panel (R20.23), and the Problems panel (R2.8.1).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import render as R  # noqa: E402
from render import (  # noqa: E402
    FILE,
    PANEL_W,
    PLACE,
    SIDE_W,
    STARS,
    SYNC_PW,
    TRASH,
    V,
    W,
    col,
    icon,
    line,
    para,
    rect,
    sprob,
    text,
    tw,
)

CAP_H = 88
SCREEN = "Laptop"
FRAMES = []   # (id, slug, step, sentence, draw)


def caption(p, fid, step, say):
    """The frame's id the owner quotes ("NA-1"), its step's words, and one sentence."""
    rect(p, 0, 0, W, CAP_H, 0, "side")
    line(p, 0, CAP_H - 0.5, W, CAP_H - 0.5, "borderStrong")
    iw = tw(fid, 17, 800) + 22
    rect(p, 20, 9, iw, 28, 8, "accentSoft", "accent")
    text(p, 20, 9, fid, 17, "text", 800, w=iw, h=28, align="center")
    x = 20 + iw + 14
    text(p, x, 10, step, 15, "accentHi", 700, h=26, w=W - 20 - x)
    para(p, 20, 46, W - 40, say, 13, "#c9cdd8")


# ------------------------------------------------------------------ what the page lists
UNREAD = ("err", "Couldn't be read", [("50 files", False)], ("refresh", "ear_off"),
          [("03 - Slack Water.mp3", "", "_Incoming/Tide Tables (2019 rip)", "folder", False),
           ("07 - Brine.mp3", "", "_Incoming/Tide Tables (2019 rip)", "folder", False),
           ("11 - Harbour Lights.ogg", "", "Old rips/Kestrel Union", "folder", False)], "…and 47 more")


def year_group(selected):
    """Glass Harbor's songs that differ in year: Small Hours' 2018 in amber, most of them 2019."""
    return ("warn", "Album's songs differ in year", [("Glass Harbor", True), (" · 1 album", False)],
            ("genre", "globe", "ear_off"),
            [("Small Hours", "Lumen Drift", ([("2018", True)],), "values", selected),
             ("Glass Harbor", "Lumen Drift", ([("2019", False)],), "values", False),
             ("Tidewater", "Lumen Drift", ([("2019", False)],), "values", False)], "…and 6 more")


SMALL_YEAR = sprob("Small Hours", "Year changed on two computers", [(V("2018"), ("Laptop",)), (V("2019"), ("Desktop",))],
                   file="03 Small Hours.flac", seed=41, now=(0,), also=("Album's songs differ in year",))
GLASS_FILES = sprob("Glass Harbor", "Two files for one song",
                    [(FILE("01 Glass Harbor (Laptop).flac", "5:09 · FLAC · 30.1 MB · download"), ("Laptop",)),
                     (FILE("01 Glass Harbor.flac", "5:11 · FLAC · 32.6 MB · CD rip"), ("Desktop",))],
                    file="01 Glass Harbor.flac", seed=211, kind="Files", mark="check", now=(0, 1))
TIDEWATER = sprob("Tidewater", "Moved on two computers", [(PLACE("Lumen Drift/Glass Harbor (2019)/"), ("Laptop",)),
                                                          (PLACE("Lumen Drift/Glass Harbor/"), ("Desktop",))],
                  file="04 Tidewater.flac", seed=77, kind="Moved", now=(1,))
UNDERTOW = sprob("Undertow", "Moved to trash on Desktop, edited on Laptop",
                 [(TRASH, ("Desktop",)), (STARS(4), ("Laptop",), "Rating changed")], kind="Trash", now=(1,))
NEAP_YEAR = sprob("Neap Tide", "Year changed on 3 computers",
                  [(V("2022"), ("Laptop",)), (V("2021"), ("Desktop",)), (V("2020"), ("Media-PC",))],
                  file="02 Neap Tide.flac", seed=131, now=(1,), latest=("Desktop", "Media-PC", "Laptop"))
ROWS8 = [
    SMALL_YEAR,
    GLASS_FILES,
    TIDEWATER,
    UNDERTOW,
    sprob("Signal Fires", "Missing on Desktop", comps=("Desktop",), kind="Missing"),
    sprob("Low Orbit", "Rating changed on two computers", artist="Kestrel Union", comps=("Desktop", "Laptop")),
    sprob("Neap Tide", "Genre changed on two computers", [(V("Ambient"), ("Laptop",)), (V("Electronic"), ("Desktop",))],
          now=(1,)),
    NEAP_YEAR,
]

# many made-up rows, for the frames whose Sync lists a thousand
TITLES = ("Low Orbit", "Moonpull", "Ebb", "Brine", "Harbour Lights", "Slack Water", "Spring Tide", "Driftwood",
          "Lanternlight", "Salt Road", "Night Ferry", "Shoreline", "Cold Front", "Breakwater", "Undertow",
          "Glass Harbor", "Sea Glass", "Long Swell", "Tidal Bore", "North Light")
ARTISTS = ("Lumen Drift", "Kestrel Union", "Halcyon Ward", "The Quiet Arcs")
WORDS = (("Year changed on two computers", ("Desktop", "Laptop")),
         ("Genre changed on two computers", ("Laptop", "Media-PC")),
         ("Rating changed on two computers", ("Desktop", "Laptop")),
         ("Moved on two computers", ("Desktop", "Laptop")),
         ("Title changed on two computers", ("Laptop", "Studio-PC")),
         ("Album artist changed on 3 computers", ("Desktop", "Laptop", "Media-PC")))


VALUES = ((V("2019"), V("2018")), (V("Ambient"), V("Electronic")), (STARS(4), STARS(3)),
          None, None,
          (V("Various Artists"), V("Lumen Drift"), V("Halcyon Ward")))


def wrow(k, title, artist):
    """A made-up row of the `k`th kind, its panel a value per computer, the first held now."""
    words, comps = WORDS[k]
    vals = VALUES[k]
    if k == 3:   # moved: the song's own artist's folder
        vals = (PLACE(f"{artist}/Night Swim (2020)/"), PLACE(f"{artist}/Night Swim/"))
    elif k == 4:   # its title in two spellings
        vals = (V(title.lower()), V(title))
    rows = [(v, (c,)) for v, c in zip(vals, comps, strict=True)]
    return sprob(title, words, rows, artist=artist, file=f"{title}.flac", seed=50 + k * 13, now=(0,))


def filler(i):
    return wrow((i * 7) % len(WORDS), TITLES[i % len(TITLES)], ARTISTS[(i // 3) % len(ARTISTS)])


def missing_row(i):
    return sprob(TITLES[i % len(TITLES)], "Missing on Desktop", artist=ARTISTS[(i // 5) % len(ARTISTS)],
                 comps=("Desktop",), kind="Missing", file=f"{TITLES[i % len(TITLES)]}.flac", seed=60 + i,
                 rows=[(V("Move to trash on every computer"), ("Desktop",)),
                       (V("Send back to Desktop"), ("Laptop", "Media-PC"))])


TIDE = ("Neap Tide", "Tidewater", "Riptide", "Tide Pool", "Low Tide", "Spring Tide", "Tide Tables", "High Tide",
        "Tidal Bore", "Turning Tide", "Tidewrack", "Red Tide")


def tide_row(i):
    return wrow((i * 5) % len(WORDS), TIDE[i % len(TIDE)], ARTISTS[(i // 4) % len(ARTISTS)])


# ------------------------------------------------------------------ the page
def chips_all(n_sync, songs):
    def draw(p, x0, y, w):
        counts = {"All": n_sync + 2, "Unreadable": 1, "Albums": 1, "Sync": n_sync, "Suggestions": 31, "Ignored": 4}
        return R.attention_filters(p, x0, y, w, counts, "All", songs,
                                   chips=("All", "Unreadable", "Albums", "Sync"))
    return draw


def chips_sync(n_sync, right):
    def draw(p, x0, y, w):
        gy, _ = R.sync_chips(p, x0, y, w, n_sync, others=(("Unreadable", 1), ("Albums", 1)))
        sw = tw(right, 12.5)
        text(p, x0 + w - sw - 2, y, right, 12.5, "muted", w=sw + 4, h=28, align="right")
        return gy + 6
    return draw


def sync_head(p, x0, y, n):
    """Sync's section under All: its heading over the grid's rows."""
    icon(p, "sync", x0 + 10, y + 16, 15, "accentHi", 1.8)
    tx = x0 + 28 + text(p, x0 + 28, y + 3, "Sync", 14, "text", 700, h=28) + 10
    text(p, tx, y + 3, f"· {n:,}", 12.5, "muted", h=28)
    return 36


def mark_row(p, x0, gy, i, title):
    """A song with a sync problem marked on its row: the sync glyph after its title."""
    icon(p, "sync", x0 + R.COLS[0] + tw(title, 13, 500) + 12, gy + 44 + 32 * i + 15, 13, "accentHi", 1.7)


def app(p, chips, items, panel, top=0, virtual=None, typed=None, badge="10"):
    """Needs attention on Laptop: the chips, then `items` from `top` (scrolled): ("lib", group,
    marks), ("head", n), ("grid", rows, sel, more); the scroll bar where they overflow (`virtual`,
    (the list's whole height, where its view starts) for a list too long to draw); `panel`, docked
    at the right: ("problems", draw) or ("sync", P) or ("missing",)."""
    pw = PANEL_W if panel[0] == "problems" else SYNC_PW
    x1 = W - pw
    R.window(p)
    R.sidebar(p, "Needs attention", attention=badge, sync="look")
    if typed:
        R.header(p, "Needs attention", None, x1=x1, toggles=False, sort=None, search="Search", search_w=200,
                 typed=typed)
    else:
        R.header(p, "Needs attention", None, x1=x1, toggles=False, sort=None, search="Search", search_w=32)
    x0 = SIDE_W + 28
    cw = x1 - x0 - 28
    y0 = chips(p, x0, 72, cw)
    view = R.H - R.BAR_H - y0
    p.save()
    p.setClipRect(R.QRectF(SIDE_W, y0 - 4, x1 - SIDE_W, view + 4), R.Qt.IntersectClip)
    y = y0 - top
    for it in items:
        if it[0] == "lib":
            h = R.attention_group(p, x0, y, cw, 0, it[1], {}, {})
            for i in it[2]:
                mark_row(p, x0, y, i, it[1][4][i][0])
            y += h + 10
        elif it[0] == "head":
            y += sync_head(p, x0, y, it[1])
        elif it[0] == "grid":
            y += R.sync_grid(p, x0, y, cw, it[1], it[2], it[3]) + 10
    p.restore()
    total, at = virtual or (y + top - y0, top)
    if total > view:   # the scroll bar: thin, its thumb as long as the view is of the list, at least 22
        th = max(22, view * view / total)
        rect(p, x1 - 12, y0 + (view - th) * at / (total - view), 4, th, 2, col("text", 0.3))
    if panel[0] == "problems":
        panel[1](p)
    elif panel[0] == "sync":
        R.sync_panel(p, x1, 52, SYNC_PW, panel[1], SCREEN, h=R.H - R.BAR_H - 52)
    else:
        missing_panel(p, x1, 52, SYNC_PW, R.H - R.BAR_H - 52)
    R.window_buttons(p)
    R.nowbar(p)


def small_hours_problems(p):
    """Small Hours' Problems panel: its library problem's card, then its sync problem's, with Settle…"""
    px, pw = R.problems_frame(p, "Small Hours", "Lumen Drift · 03 Small Hours.flac", seed=41)
    y = 160
    h, _ = R.group_card(p, px, y, pw, "Album's songs differ in year", [("2018", 2, True), ("2019", 7, False)],
                        ("genre", "globe", "ear_off"))
    y += h + 12

    def values(p, cx, yy, cw):
        for v, comp in (("2018", "Laptop"), ("2019", "Desktop")):
            rect(p, cx - 6, yy, cw + 12, 30, 8, "raised")
            if comp == SCREEN:
                R.here_pin(p, cx + 6, yy + 15)
            text(p, cx + 20, yy, v, 13, "text", 600, h=30)
            R.pills(p, cx + cw, yy + 5, (comp,))
            yy += 34
        bw = tw("Settle…", 12.5, 600) + 32
        R.button(p, cx + cw - bw, yy + 6, "Settle…", "ghost", h=30, w=bw, size=12.5)

    R.problem_card(p, px, y, pw, "Year changed on two computers", "Sync: changed apart on Desktop and Laptop",
                   content=values, content_h=34 * 2 + 36, border=col("accent", 0.5))


def missing_panel(p, x, y, w, h):
    """One problem for a scan's missing songs: the songs listed (they scroll), then the two rows,
    Move to trash on every computer and Send back to Desktop, the pin on Laptop's; Apply dimmed."""
    rect(p, x, y, w, h, 0, "side")
    line(p, x + 0.5, y, x + 0.5, y + h, "border")
    ix, iw = x + 18, w - 36
    yy = y + 16
    rect(p, ix, yy, 52, 52, 7, "raised", "borderStrong")
    icon(p, "computer", ix + 26, yy + 26, 22, "muted")
    text(p, ix + 64, yy, "Desktop", 15, "text", 700, h=22, w=iw - 64)
    text(p, ix + 64, yy + 22, "1,200 songs missing", 12, "muted", h=18, w=iw - 64)
    text(p, ix + 64, yy + 40, "Found by a scan on Desktop", 11.5, "faint", h=16, w=iw - 64)
    yy += 66
    line(p, ix, yy + 0.5, ix + iw, yy + 0.5, "border")
    yy += 10
    icon(p, "attention", ix + 8, yy + 11, 14, "warn", 1.8)
    text(p, ix + 24, yy, "Desktop is missing 1,200 songs", 13.5, "text", 700, h=22, w=iw - 24)
    yy += 32
    lh = 26 * 9 + 8
    rect(p, ix, yy, iw, lh, 9, "input", "border")
    p.save()
    p.setClipRect(R.QRectF(ix, yy + 1, iw, lh - 2))
    for i in range(9):
        ry = yy + 4 + 26 * i
        t = TITLES[(i + 3) % len(TITLES)]
        tx = ix + 12 + text(p, ix + 12, ry, t, 12.5, "text", 500, h=26)
        text(p, tx, ry, " · " + ARTISTS[(i // 5) % len(ARTISTS)], 12, "muted", h=26, w=iw - 30 - tx + ix)
    p.restore()
    rect(p, ix + iw - 8, yy + 6, 4, max(14, (lh - 12) * 9 / 1200), 2, col("text", 0.3))
    yy += lh + 12
    for words, comps in (("Move to trash on every computer", ("Desktop",)),
                         ("Send back to Desktop", ("Laptop", "Media-PC"))):
        rect(p, ix, yy, iw, 62, 9, "surface", "border")
        R.radio(p, ix + 12, yy + 9, False)
        if SCREEN in comps:
            R.here_pin(p, ix + 41, yy + 17)
        text(p, ix + 54, yy + 7, words, 13, "text", 600, h=20, w=iw - 64)
        R.pills(p, ix + iw - 10, yy + 34, comps)
        yy += 68
    bw = tw("Apply", 12.5, 600) + 32
    p.setOpacity(0.4)
    R.button(p, ix + iw - bw, y + h - 16 - 32, "Apply", "primary", h=32, w=bw, size=12.5)
    p.setOpacity(1)


# ------------------------------------------------------------------ the frames
def frame(fid, slug, step, say):
    def add(fn):
        FRAMES.append((fid, slug, step, say, fn))
        return fn
    return add


@frame("NA-1", "all-library-song", "All, a library song selected",
       "Under All, the library's headings come first, then a Sync section in the chips' order, its rows the "
       "grid's; Small Hours, selected under its album's heading and marked for its sync problem, opens the "
       "Problems panel with a card per problem, the sync one's Settle… opening the sync panel in the same place.")
def na1(p):
    app(p, chips_all(8, "63 songs"),
        [("lib", UNREAD, ()), ("lib", year_group(True), (0,)), ("head", 8), ("grid", ROWS8, None, 0)],
        ("problems", small_hours_problems))


@frame("NA-2", "all-sync-row", "All, a sync row selected",
       "The same page scrolled down to its Sync section: Small Hours' year row is selected, and the sync "
       "panel is docked in the Problems panel's place, its row per value, the pin on Laptop's 2018, and "
       "\"Also:\" its library problem.")
def na2(p):
    app(p, chips_all(8, "63 songs"),
        [("lib", UNREAD, ()), ("lib", year_group(False), (0,)), ("head", 8), ("grid", ROWS8, SMALL_YEAR, 0)],
        ("sync", SMALL_YEAR), top=250)


BIG = [SMALL_YEAR, GLASS_FILES, TIDEWATER, UNDERTOW, NEAP_YEAR]


@frame("NA-3", "all-sync-large-a", "All, Sync large · Option A: the section shows a few",
       "Sync has 1,214 rows: under All its section shows the first 5, then \"…and 1,209 more\", which lists "
       "the rest in place, as a library heading's does; the page stays short and the library's headings "
       "stay near.")
def na3(p):
    app(p, chips_all(1214, "1,267 songs"),
        [("lib", UNREAD, ()), ("lib", year_group(False), (0,)), ("head", 1214), ("grid", BIG, TIDEWATER, 1209)],
        ("sync", TIDEWATER), top=140, badge="1,216")


@frame("NA-4", "all-sync-large-b", "All, Sync large · Option B: the section lists all",
       "Under All the Sync section lists every one of its 1,214 rows, each made as it scrolls into view: "
       "the page is long (the scroll bar's thumb small), and the library's headings are far above.")
def na4(p):
    first = 610
    rows = [filler(i) for i in range(first, first + 16)]
    sel = rows[5]
    head = 406   # where Sync's grid starts, under the library's headings and its own heading
    total = head + 6 + 40 * 1214 + 6
    top = head + 6 + 40 * first + 20
    app(p, chips_all(1214, "1,267 songs"), [("grid", rows, sel, 0)], ("sync", sel), top=20,
        virtual=(total, top), badge="1,216")


@frame("NA-5", "sync-search", "Sync chosen, many rows, searched",
       "With Sync chosen (1,214 rows), the search box's \"Tide\" leaves the rows whose song matches, "
       "\"24 of 1,214\" at the line's right where the songs' count goes; the grid is scrolled to the "
       "middle of them, its scroll bar saying so.")
def na5(p):
    rows = [tide_row(i) for i in range(24)]
    sel = rows[11]
    app(p, chips_sync(1214, "24 of 1,214"), [("grid", rows, sel, 0)], ("sync", sel), top=6 + 40 * 8, typed="Tide",
        badge="1,216")


MISSING_ONE = sprob("Desktop is missing 1,200 songs", None, artist=None, comps=("Desktop",), kind="Missing")


@frame("NA-6", "missing-one-row", "Option: many missing songs as one row",
       "Like many deletes, a scan on Desktop finding 1,200 songs missing at once is one row, \"Desktop is "
       "missing 1,200 songs\"; its panel lists the songs, which scroll, over two rows, Move to trash on every "
       "computer or Send back to Desktop, and Apply settles all 1,200.")
def na6(p):
    rows = [SMALL_YEAR, GLASS_FILES, MISSING_ONE, TIDEWATER, UNDERTOW, NEAP_YEAR]
    app(p, chips_sync(len(rows), "1,205 songs"), [("grid", rows, MISSING_ONE, 0)], ("missing",), badge="8")


@frame("NA-7", "missing-row-each", "Option: missing songs one row each · as decided",
       "The same 1,200 songs as 1,200 rows, \"Missing on Desktop\" each with its own panel and Apply: "
       "Sync's count is 1,205 and the grid scrolls far, its thumb small.")
def na7(p):
    rows = [SMALL_YEAR, GLASS_FILES] + [missing_row(i) for i in range(14)]
    sel = rows[4]
    view = R.H - R.BAR_H - 116
    total = 6 + 40 * 1205 + 6
    app(p, chips_sync(1205, "1,205 songs"), [("grid", rows, sel, 0)], ("sync", sel),
        virtual=(max(total, view + 1), 0), badge="1,207")


def main(filters):
    R.QGuiApplication(sys.argv[:1])
    (R.OUT / "aids").mkdir(exist_ok=True)
    for fid, slug, step, say, fn in FRAMES:
        if filters and not any(f in fid for f in filters):
            continue

        def draw(p, fid=fid, step=step, say=say, fn=fn):
            caption(p, fid, step, say)
            p.save()
            p.setClipRect(R.QRectF(0, CAP_H, W, R.H - CAP_H))
            p.translate(0, CAP_H)
            full = R.H
            R.H = full - CAP_H   # render.py's parts read the window's height from H
            try:
                fn(p)
            finally:
                R.H = full
                p.restore()

        R.render(f"aids/{fid}-{slug}", draw)
        print(fid, slug)


if __name__ == "__main__":
    main(sys.argv[1:])

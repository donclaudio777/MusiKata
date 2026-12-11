# Needs attention and Sync: decision aids (#176)

Not the app's mockups: labelled frames drawn by `../src/aids_na.py` for the owner's decisions on #176,
on how Needs attention's library problems (R2.8, R2.8.1, R2.8.2) and Sync's grid (R20.23) work
together, and how large lists behave. Each frame is the whole app window on Laptop under a caption
band: its id (NA-1) for quoting, its step, and one sentence. Computers keep their colours: Desktop
blue, Laptop amber, Media-PC violet, Studio-PC teal. The counts follow R2.8: a library heading counts
as one problem, whatever its songs, and each sync row as one.

| Frame | Step | What it shows |
|---|---|---|
| [NA-1](NA-1-all-library-song.png) | All, a library song selected | Under All, the library's headings come first, then a Sync section in the chips' order, its rows the grid's; Small Hours, selected under its album's heading and marked for its sync problem, opens the Problems panel with a card per problem, the sync one's Settle… opening the sync panel in the same place. |
| [NA-2](NA-2-all-sync-row.png) | All, a sync row selected | The same page scrolled down to its Sync section: Small Hours' year row is selected, and the sync panel is docked in the Problems panel's place, its row per value, the pin on Laptop's 2018, and "Also:" its library problem. |
| [NA-3](NA-3-all-sync-large-a.png) | All, Sync large · Option A: the section shows a few | Sync has 1,214 rows: under All its section shows the first 5, then "…and 1,209 more", which lists the rest in place, as a library heading's does; the page stays short and the library's headings stay near. |
| [NA-4](NA-4-all-sync-large-b.png) | All, Sync large · Option B: the section lists all | Under All the Sync section lists every one of its 1,214 rows, each made as it scrolls into view: the page is long (the scroll bar's thumb small), and the library's headings are far above. |
| [NA-5](NA-5-sync-search.png) | Sync chosen, many rows, searched | With Sync chosen (1,214 rows), the search box's "Tide" leaves the rows whose song matches, "24 of 1,214" at the line's right where the songs' count goes; the grid is scrolled to the middle of them, its scroll bar saying so. |
| [NA-6](NA-6-missing-one-row.png) | Option: many missing songs as one row | Like many deletes, a scan on Desktop finding 1,200 songs missing at once is one row, "Desktop is missing 1,200 songs"; its panel lists the songs, which scroll, over two rows, Move to trash on every computer or Send back to Desktop, and Apply settles all 1,200. |
| [NA-7](NA-7-missing-row-each.png) | Option: missing songs one row each · as decided | The same 1,200 songs as 1,200 rows, "Missing on Desktop" each with its own panel and Apply: Sync's count is 1,205 and the grid scrolls far, its thumb small. |

# Sync conflicts: decision aids (#176)

Not the app's mockups: labelled sequences of every conflict of R20.21 and R20.22, and the
combinations the rules allow with up to four computers (Desktop, Laptop, Media-PC, Studio-PC),
drawn by `../src/conflicts.py` for the owner's decisions on #176. Each case runs: Before (what each
computer did, apart), Settled automatically, Listed, then a Result per choice. Listed is Needs
attention, as decided on #176, on a computer that took part (one whose choice lost where there is
one; the frame's labels and "this screen" name it): its Sync chip chosen, a grid of problems, one a
row in words with the pills of the computers involved, and the selected problem's panel, a row per
distinct value (a radio mark, or a checkbox for files at one path), checked where it is what every
computer holds, the pin on this computer's own choice, a pill per computer that chose it, and
Apply. A Result is that panel with
a row chosen and Apply pressed, then the grid afterwards. Every frame's "What each computer holds"
shows the four computers' files, values and trash. Where the model leaves a case open, each plausible
option is its own sequence (Option A, B, C). Each frame's id (C1b-3) is drawn at its top left, for
quoting.

## C1a. Same field, two computers, two values

| Frame | Step | What happens |
|---|---|---|
| [C1a-1](C1a-1-before.png) | Before | Desktop and Laptop each fix the year of Small Hours while apart, to different years. |
| [C1a-2](C1a-2-settled.png) | Settled automatically | Every computer ends with Laptop's 2018, the later change; Desktop's 2019 is kept only as a choice in Needs attention. |
| [C1a-3](C1a-3-listed.png) | Listed | Desktop lists one problem, a row of the Sync grid; its panel has a row per value with whose it is: 2018, which every computer holds, checked; the pin on 2019, Desktop's own choice, which lost. The Sync chip's menu is open. |
| [C1a-3w](C1a-3w-app-width.png) | Listed, at the app's width | C1a-3 at the app's own width: with room, each row is one line, and the pills sit at its right end. |
| [C1a-4](C1a-4-keep-laptops.png) | Choice: Laptop's 2018 | Apply with 2018, the value every computer holds, changes no file: the problem goes on every computer, and the choice is a Change history entry that Undo reverses. |
| [C1a-5](C1a-5-keep-desktops.png) | Choice: Desktop's 2019 | Apply with Desktop's 2019 checked writes 2019 on every computer, as an ordinary change that syncs; the problem goes everywhere. |

## C1b. Same field, three computers, three values

| Frame | Step | What happens |
|---|---|---|
| [C1b-1](C1b-1-before.png) | Before | Three computers set the same field to three different years, none seeing the others. |
| [C1b-2](C1b-2-settled.png) | Settled automatically | Every computer ends with 2017, the latest of the three. |
| [C1b-3](C1b-3-listed.png) | Listed | One problem for the song and field: "Year changed on 3 computers", a row per value, each with the pill of the computer that chose it; the pin marks Desktop's own 2019. |
| [C1b-4](C1b-4-keep-media-pcs.png) | Choice: Media-PC's 2017 | Apply with the value that won changes no file; the problem goes everywhere. |
| [C1b-5](C1b-5-keep-desktops.png) | Choice: Desktop's 2019 | Desktop's 2019 is written everywhere, a change of its own; the problem goes. |
| [C1b-6](C1b-6-keep-laptops.png) | Choice: Laptop's 2018 | Laptop's 2018 is written everywhere; the problem goes. |

## C1c. Same field, four computers: two agree, two differ

| Frame | Step | What happens |
|---|---|---|
| [C1c-1](C1c-1-before.png) | Before | All four set the year apart: Desktop and Media-PC both choose 2019, Laptop 2018, Studio-PC 2017. |
| [C1c-2](C1c-2-settled.png) | Settled automatically | Every computer ends with 2019 because Media-PC's change is the latest; Desktop chose 2019 too. |
| [C1c-3](C1c-3-listed.png) | Listed | One problem: 2019 is one row with Desktop's and Media-PC's pills, checked as every computer holds it; the pin marks 2017, Studio-PC's own choice, which lost. |
| [C1c-4](C1c-4-keep-2019.png) | Choice: 2019 | Apply with the value that won changes no file; the problem goes. |
| [C1c-5](C1c-5-keep-laptops.png) | Choice: Laptop's 2018 | Laptop's 2018 is written everywhere. |
| [C1c-6](C1c-6-keep-studio-pcs.png) | Choice: Studio-PC's 2017 | Studio-PC's own 2017 is written everywhere. |

## C1d. Two fields of one song, each set two ways in one save

| Frame | Step | What happens |
|---|---|---|
| [C1d-1](C1d-1-before.png) | Before | Desktop and Laptop each change Year and Genre of Small Hours in one save, differently. |
| [C1d-2](C1d-2-settled.png) | Settled automatically | Every computer ends with Laptop's 2018 and Ambient. |
| [C1d-3](C1d-3-listed.png) | Listed | Two rows for one song, one per field; Year's panel links Genre's under Also. |
| [C1d-4](C1d-4-year-desktops.png) | Choice: Year, Desktop's | Desktop's 2019 is written everywhere; Genre stays listed, the row selected next. |
| [C1d-5](C1d-5-then-genre-desktops.png) | Then: Genre, Desktop's | Desktop's Electronic too: the song now has both fields as Desktop had them, two choices, two entries. |
| [C1d-6](C1d-6-year-laptops.png) | Choice: Year, Laptop's | Keeping the value that won changes no file; Genre stays listed. |

## C1g. Two fields of one song, each set in its own save

| Frame | Step | What happens |
|---|---|---|
| [C1g-1](C1g-1-before.png) | Before | The same two fields as C1d, but each changed in its own save, at different times. |
| [C1g-2](C1g-2-settled.png) | Settled automatically | Every computer ends with Laptop's Year and Desktop's Genre: each field has its own winner. |
| [C1g-3](C1g-3-listed.png) | Listed | Two rows for one song, each field with its own winner; on Desktop, Year's panel pins its own 2019, which lost, and checks Laptop's 2018; Genre's would pin and check Desktop's Electronic. |
| [C1g-4](C1g-4-genre-keep-laptops.png) | Choice: Genre, Laptop's | Laptop's Ambient is written everywhere; Year stays listed until it is chosen too. |
| [C1g-5](C1g-5-year-keep-desktops.png) | Choice: Year, Desktop's | Desktop's 2019 is written everywhere; Genre stays listed. |

## C1e. One field set two ways on a whole album

| Frame | Step | What happens |
|---|---|---|
| [C1e-1](C1e-1-before.png) | Before | Desktop and Laptop each set the year of a whole album, 12 songs, in one save each, differently. |
| [C1e-2](C1e-2-settled.png) | Settled automatically | Every computer ends with 2018 on all 12 songs. |
| [C1e-3](C1e-3-listed-option-a-per-song.png) | Listed, Option A | Option A: twelve rows, one a song, each chosen alone; there is no choice for all. |
| [C1e-4](C1e-4-listed-option-b-album.png) | Listed, Option B | Option B: one row for the album, as the two saves made it; each value's row says the songs it covers. |
| [C1e-5](C1e-5-option-a-one-song.png) | Option A: one song, Desktop's | Option A: Tidewater takes Desktop's 2019; the other 11 stay listed, the next one selected. |
| [C1e-6](C1e-6-option-b-desktops.png) | Option B: Desktop's | Option B: Desktop's 2019 is written on all 12 songs everywhere, one Change history entry; the row goes. |
| [C1e-7](C1e-7-option-b-laptops.png) | Option B: Laptop's | Keeping the value that won changes no file; the row goes. |

## C1f. A rating set two ways

| Frame | Step | What happens |
|---|---|---|
| [C1f-1](C1f-1-before.png) | Before | Desktop and Laptop each rate the same song while apart, differently. |
| [C1f-2](C1f-2-settled.png) | Settled automatically | Every computer ends with Laptop's 3 stars. |
| [C1f-3](C1f-3-listed.png) | Listed | Desktop lists the rating, each value as stars: Laptop's 3, which every computer holds, checked; the pin on Desktop's own 5. |
| [C1f-4](C1f-4-keep-laptops.png) | Choice: Laptop's 3 stars | Nothing is written; the problem goes everywhere. |
| [C1f-5](C1f-5-keep-desktops.png) | Choice: Desktop's 5 stars | 5 stars is written everywhere; the problem goes. |

## C2a. Two computers add different files at one path

| Frame | Step | What happens |
|---|---|---|
| [C2a-1](C2a-1-before.png) | Before | Desktop and Laptop each add a different file under the same name in the same folder. |
| [C2a-2](C2a-2-settled.png) | Settled automatically | Every computer holds both files: Desktop's under the name, Laptop's renamed "(Laptop)". |
| [C2a-3](C2a-3-listed.png) | Listed | A checkbox per file, both checked as every computer holds both; the pin marks the file Laptop added. A file left unchecked goes to every computer's trash; Apply needs one checked. |
| [C2a-4](C2a-4-keep-desktops.png) | Choice: Desktop's only | Laptop's file, unchecked, goes to the trash on every computer, each its own trash; Desktop's stays. |
| [C2a-5](C2a-5-keep-laptops-option-a-plain-name.png) | Choice: Laptop's only, Option A | Option A: Desktop's file goes to every trash, and Laptop's takes the plain name back, everywhere. |
| [C2a-6](C2a-6-keep-laptops-option-b-stays.png) | Choice: Laptop's only, Option B | Option B: Desktop's file goes to every trash, and Laptop's keeps its "(Laptop)" name: R20 doesn't say it is renamed back. |
| [C2a-7](C2a-7-keep-both.png) | Choice: both | Apply with both checked: both stay as they are on every computer; the problem goes. |

## C2b. Three computers add three different files at one path

| Frame | Step | What happens |
|---|---|---|
| [C2b-1](C2b-1-before.png) | Before | Three computers each add a different file under one name, apart. |
| [C2b-2](C2b-2-settled.png) | Settled automatically | Every computer holds the three files, the two later ones renamed by their computers' names. |
| [C2b-3](C2b-3-listed.png) | Listed | One problem with three checkbox rows: check the files to keep; the rest go to every trash. |
| [C2b-4](C2b-4-keep-desktops.png) | Choice: Desktop's only | The other two go to the trash on every computer. |
| [C2b-5](C2b-5-keep-laptops.png) | Choice: Laptop's only | Desktop's and Media-PC's go to every trash; Laptop's takes the plain name (C2a's Option A for the name). |
| [C2b-6](C2b-6-keep-media-pcs.png) | Choice: Media-PC's only | The other two go to every trash; Media-PC's takes the plain name. |
| [C2b-7](C2b-7-keep-laptops-and-media-pcs.png) | Choice: Laptop's and Media-PC's | Desktop's goes to every trash; Laptop's, the earliest added of the two kept, takes the plain name, and Media-PC's keeps "(Media-PC)". |
| [C2b-8](C2b-8-keep-all.png) | Choice: all three | All three stay; the problem goes. |

## C2c. Four computers: two add the same file, two different ones

| Frame | Step | What happens |
|---|---|---|
| [C2c-1](C2c-1-before.png) | Before | Desktop and Media-PC add the identical file; Laptop and Studio-PC each add a different one, all apart. |
| [C2c-2](C2c-2-settled-option-a-earliest.png) | Settled, Option A | Option A: the identical file counts from its earliest add and keeps the name; the other two are renamed. |
| [C2c-3](C2c-3-settled-option-b-latest.png) | Settled, Option B | Option B: the identical file counts from its latest add, so it is renamed "(Media-PC)". |
| [C2c-4](C2c-4-listed-option-a.png) | Listed, Option A | Option A: three files, the CD rip one row with the pills of both computers that added it. |
| [C2c-5](C2c-5-listed-option-b.png) | Listed, Option B | Option B: the same three files, but the vinyl rip under the plain name. |
| [C2c-6](C2c-6-option-a-keep-desktops.png) | Option A: the CD rip only | The CD rip stays under the name; Laptop's and Studio-PC's go to every trash. |
| [C2c-7](C2c-7-option-a-keep-studio-pcs.png) | Option A: Studio-PC's only | The CD rip and Laptop's go to every trash; Studio-PC's takes the plain name. |
| [C2c-8](C2c-8-option-a-keep-all.png) | Option A: all three | All three stay; the problem goes. |
| [C2c-9](C2c-9-option-b-keep-media-pcs.png) | Option B: the CD rip only | Option B: keeping the CD rip moves it back to the plain name; the other two go to every trash. |

## C2d. Two files at one path, then one edited on a third computer

| Frame | Step | What happens |
|---|---|---|
| [C2d-1](C2d-1-before.png) | Before | C2a's start: two different files under one name. |
| [C2d-2](C2d-2-settled.png) | Settled automatically | Every computer holds both files; the problem waits for a choice. |
| [C2d-3](C2d-3-media-pc-edits.png) | Then: Media-PC edits Laptop's file | Before anyone chooses, Media-PC fixes the year of Laptop's file. |
| [C2d-4](C2d-4-listed.png) | Listed | The edit reaches every computer; the panel shows Laptop's file with Media-PC's year under it. |
| [C2d-5](C2d-5-keep-desktops-edit-seen.png) | Choice: Desktop's only, the edit seen | Laptop had the edit when it chose, so the trash comes after it: Laptop's file, edit and all, goes to every trash. |
| [C2d-6](C2d-6-keep-desktops-edit-unseen.png) | Choice: Desktop's only, the edit not yet seen | Had Laptop chosen before the edit reached it, its trash and the edit would be made apart: the edit wins (C4): the file comes back with it, each trash keeping its copy, and a new problem asks. |
| [C2d-7](C2d-7-keep-laptops.png) | Choice: Laptop's only | Desktop's file goes to every trash; Laptop's, with Media-PC's 2021, takes the plain name (C2a's Option A). |
| [C2d-8](C2d-8-keep-both.png) | Choice: both | Both stay, the edit with Laptop's file. |

## C3a. Moved two ways on two computers

| Frame | Step | What happens |
|---|---|---|
| [C3a-1](C3a-1-before.png) | Before | Desktop and Laptop each move the same song to a different folder, apart. |
| [C3a-2](C3a-2-settled.png) | Settled automatically | Every computer ends with the song in Laptop's folder. |
| [C3a-3](C3a-3-listed.png) | Listed | Desktop lists both places, each a folder path drawn as a link; the pin marks Singles, where Desktop moved it, the check Laptop's place, where the song is. |
| [C3a-4](C3a-4-keep-laptops.png) | Choice: Laptop's place | Nothing moves; the problem goes. |
| [C3a-5](C3a-5-keep-desktops.png) | Choice: Desktop's place | The song moves to Singles on every computer. |

## C3b. Moved three ways on three computers

| Frame | Step | What happens |
|---|---|---|
| [C3b-1](C3b-1-before.png) | Before | Three computers move the same song to three places, apart. |
| [C3b-2](C3b-2-settled.png) | Settled automatically | Every computer ends with the song in Favourites. |
| [C3b-3](C3b-3-listed.png) | Listed | One problem with the three places and whose each is. |
| [C3b-4](C3b-4-keep-media-pcs.png) | Choice: Media-PC's place | Nothing moves; the problem goes. |
| [C3b-5](C3b-5-keep-desktops.png) | Choice: Desktop's place | The song moves to Singles everywhere. |
| [C3b-6](C3b-6-keep-laptops.png) | Choice: Laptop's place | The song moves to Glass Harbor (2019) everywhere. |

## C3c. Moved on one, while another adds a different file at the destination

| Frame | Step | What happens |
|---|---|---|
| [C3c-1](C3c-1-before.png) | Before | Desktop moves the album version into Singles while Laptop adds the single edit under that very name. |
| [C3c-2](C3c-2-settled-option-a-later-renamed.png) | Settled, Option A | Option A: both files in Singles, Laptop's (the later) renamed "(Laptop)". |
| [C3c-3](C3c-3-settled-option-b-move-renamed.png) | Settled, Option B | Option B: Laptop's file keeps the name; Desktop's moved song is renamed. |
| [C3c-4](C3c-4-settled-option-c-move-undone.png) | Settled, Option C | Option C: Desktop's move is undone everywhere; a problem says why. |
| [C3c-5](C3c-5-listed-option-a.png) | Listed, Option A | Option A: one problem, two files for one song; not a move problem too, as only Desktop moved it. |
| [C3c-6](C3c-6-listed-option-b.png) | Listed, Option B | Option B: the same one problem, the moved file renamed. |
| [C3c-7](C3c-7-listed-option-c.png) | Listed, Option C | Option C: one problem of a new kind, a move that couldn't be made: where it was, or the move under a new name. |
| [C3c-8](C3c-8-option-a-keep-desktops.png) | Option A: Desktop's only | Laptop's single edit goes to every trash; the moved song stays in Singles. |
| [C3c-9](C3c-9-option-a-keep-laptops.png) | Option A: Laptop's only | The album version goes to every trash (it is gone from the album too); the single takes the name. |
| [C3c-10](C3c-10-option-a-keep-both.png) | Option A: both | Both stay in Singles; the problem goes. |

## C4a. Moved to the trash on one, edited on another

| Frame | Step | What happens |
|---|---|---|
| [C4a-1](C4a-1-before.png) | Before | Desktop moves Small Hours to its trash while Laptop fixes its year, apart. |
| [C4a-2](C4a-2-settled.png) | Settled automatically | The song stays everywhere with Laptop's year; Desktop gets it back, and its trash keeps the old copy. |
| [C4a-3](C4a-3-listed.png) | Listed | Desktop lists one problem: the edit, which every computer holds, checked; or Moved to trash, pinned as Desktop's own choice. |
| [C4a-4](C4a-4-keep.png) | Choice: the edit | The song stays with the edit; the problem goes. |
| [C4a-5](C4a-5-move-to-trash.png) | Choice: Moved to trash | Each computer moves the song, edit and all, to its own trash; Desktop's trash then holds both copies. |

## C4b. Trash on one, conflicting edits on two others

| Frame | Step | What happens |
|---|---|---|
| [C4b-1](C4b-1-before.png) | Before | Desktop trashes the song while Laptop and Media-PC set its year differently, all apart. |
| [C4b-2](C4b-2-settled.png) | Settled automatically | The song stays everywhere with Media-PC's 2017; Desktop gets it back. |
| [C4b-3](C4b-3-listed.png) | Listed | One problem with the trash and both edits, a row each. |
| [C4b-4](C4b-4-keep-media-pcs.png) | Choice: Media-PC's edit | Nothing is written; the problem goes. |
| [C4b-5](C4b-5-keep-laptops.png) | Choice: Laptop's edit | 2018 is written everywhere; the song stays. |
| [C4b-6](C4b-6-move-to-trash.png) | Choice: Moved to trash | The song goes to every computer's trash, as Desktop first wanted. |

## C4c. Trash on two computers, an edit on a third

| Frame | Step | What happens |
|---|---|---|
| [C4c-1](C4c-1-before.png) | Before | Desktop and Media-PC both trash the song while Laptop edits it, apart. |
| [C4c-2](C4c-2-settled.png) | Settled automatically | The song stays everywhere; both computers that trashed it get it back. |
| [C4c-3](C4c-3-listed.png) | Listed | One problem; Moved to trash is one row with the pills of both computers that trashed it. |
| [C4c-4](C4c-4-keep.png) | Choice: the edit | The song stays; the problem goes. |
| [C4c-5](C4c-5-move-to-trash.png) | Choice: Moved to trash | Every computer's trash gets the song; Desktop's and Media-PC's then hold two copies each. |

## C4d. Moved to the trash on one, moved on another

| Frame | Step | What happens |
|---|---|---|
| [C4d-1](C4d-1-before.png) | Before | Desktop trashes the song while Laptop moves it. |
| [C4d-2](C4d-2-settled.png) | Settled automatically | The song stays everywhere in Laptop's new place. |
| [C4d-3](C4d-3-listed.png) | Listed | The row's words say "moved" where R20's heading said "edited"; the panel shows the new place, or Moved to trash. |
| [C4d-4](C4d-4-keep.png) | Choice: Laptop's place | The song stays in Singles; the problem goes. |
| [C4d-5](C4d-5-move-to-trash.png) | Choice: Moved to trash | Every computer's trash gets the song from Singles. |

## C4e. Moved to the trash on one, its audio replaced on another

| Frame | Step | What happens |
|---|---|---|
| [C4e-1](C4e-1-before.png) | Before | Desktop trashes the song while Laptop replaces its audio with a better rip, which puts the old file in Laptop's trash. |
| [C4e-2](C4e-2-settled.png) | Settled automatically | Every computer ends with the FLAC rip; every trash has the old MP3. |
| [C4e-3](C4e-3-listed.png) | Listed | Desktop lists it: the new file, drawn as a file with its ▶, checked, or Moved to trash, Desktop's own choice, pinned. |
| [C4e-4](C4e-4-keep.png) | Choice: the new file | The FLAC rip stays; the problem goes. |
| [C4e-5](C4e-5-move-to-trash.png) | Choice: Moved to trash | The FLAC rip goes to every trash too; each trash then holds both rips. |

## C5a. One song changed and moved two ways at once

| Frame | Step | What happens |
|---|---|---|
| [C5a-1](C5a-1-before.png) | Before | Desktop and Laptop each change the year and move the song, differently. |
| [C5a-2](C5a-2-settled.png) | Settled automatically | Every computer ends with Laptop's year, in Laptop's folder. |
| [C5a-3](C5a-3-listed.png) | Listed | Two rows for one song, each panel linking the other under Also; each is chosen apart, in either order. |
| [C5a-4](C5a-4-order-1-year-first.png) | Order 1: the year first | Desktop's 2019 is written everywhere; the place stays listed, selected next. |
| [C5a-5](C5a-5-order-1-then-place.png) | Order 1: then the place | The song moves to Singles everywhere; nothing of it is left to settle. |
| [C5a-6](C5a-6-order-2-place-first.png) | Order 2: the place first | The song moves to Singles everywhere; the year stays listed. |
| [C5a-7](C5a-7-order-2-then-year.png) | Order 2: then the year | The same end as Order 1: 2019, in Singles. |

## C5b. One problem settled two ways on two computers while apart

| Frame | Step | What happens |
|---|---|---|
| [C5b-1](C5b-1-listed.png) | Before: listed | C1a's problem (Laptop's 2018 won, Desktop's 2019 listed) is on every computer; Laptop is away from the others. |
| [C5b-2](C5b-2-desktop-chooses-its-own.png) | Apart: Desktop chooses its own | Desktop chooses its own 2019; Media-PC and Studio-PC get it; Laptop, away, doesn't. |
| [C5b-3](C5b-3-laptop-keeps-its-own.png) | Apart: Laptop keeps its own | Laptop, still away, applies its own 2018 at 11:03: pin and check on one row, as it holds its own value. |
| [C5b-4](C5b-4-settled.png) | Settled automatically | When Laptop is back, its later choice, 2018, stands everywhere. |
| [C5b-5](C5b-5-listed.png) | Listed again | Listed again, between the two choices: Laptop's 2018 checked, the pin on Desktop's own 2019. |
| [C5b-6](C5b-6-keep-laptops.png) | Choice: Laptop's 2018 | Nothing is written; the problem goes. |
| [C5b-7](C5b-7-keep-desktops.png) | Choice: Desktop's 2019 | 2019 is written everywhere; the problem goes. |

## C5c. A problem settled while one computer is away with its own edit

| Frame | Step | What happens |
|---|---|---|
| [C5c-1](C5c-1-listed.png) | Before: listed | C1a's problem on Desktop; Media-PC went away after getting Laptop's 2018. |
| [C5c-2](C5c-2-keep-desktops-while-away.png) | Choice while Media-PC is away | Desktop chooses its own 2019 at 11:00; the computers it can reach get it. |
| [C5c-3](C5c-3-media-pc-edits.png) | Meanwhile, on Media-PC | Media-PC, still away, sets the year to 2017 at 11:05. |
| [C5c-4](C5c-4-settled.png) | Settled automatically | When Media-PC is back, its later edit, 2017, stands everywhere; Desktop's choice is listed against it. |
| [C5c-5](C5c-5-listed.png) | Listed | Year changed on two computers: Media-PC's 2017, held now, checked; the pin on Desktop's own 2019. |
| [C5c-6](C5c-6-keep-media-pcs.png) | Choice: Media-PC's 2017 | 2017 stays; the problem goes. |
| [C5c-7](C5c-7-keep-desktops.png) | Choice: Desktop's 2019 | 2019 is written everywhere again; the problem goes. |

## C6. The first pairing: songs that differ

| Frame | Step | What happens |
|---|---|---|
| [C6-1](C6-1-before.png) | Before | Two libraries set up apart are paired; three songs match by sound but differ in tags, place or both. |
| [C6-2](C6-2-settled.png) | Settled automatically | The songs only one side had are sent; the three that differ stay as each computer had them. |
| [C6-3](C6-3-listed-option-a-per-field.png) | Listed, Option A | Option A: a row per song and field, each settled alone. Nothing is checked, as the two sides hold different values; the pin marks Laptop's own. |
| [C6-4](C6-4-listed-option-b-pairing.png) | Listed, Option B | Option B: one row for the pairing; its panel lists the songs with a choice each, and Use Desktop's or Use Laptop's chooses for all. |
| [C6-5](C6-5-option-a-signal-fires-laptops.png) | Option A: Signal Fires, Laptop's | Signal Fires takes Laptop's 2021 on Desktop too, and syncs from now on. |
| [C6-6](C6-6-option-a-neap-tide-title.png) | Option A: Neap Tide's title, Desktop's | Only the title is settled, Desktop's "Neap Tide"; its place still differs and stays listed, selected next. |
| [C6-7](C6-7-option-b-use-desktops.png) | Option B: Use Desktop's | Laptop takes Desktop's values and places for all three: its files are retagged and moved; nothing goes to a trash. |
| [C6-8](C6-8-option-b-use-laptops.png) | Option B: Use Laptop's | Desktop takes Laptop's values and places for all three. |

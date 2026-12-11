# Sync conflicts: decision aids (#176)

Not the app's mockups: labelled sequences of every conflict of R20.21 and R20.22, and the
combinations the rules allow with up to four computers (Desktop, Laptop, Media-PC, Studio-PC),
drawn by `../src/conflicts.py` for the owner's decisions on #176. Each case runs: Before (what each
computer did, apart), Settled automatically, Listed (on Studio-PC unless the frame says), then a
Result per choice. Every frame's "What each computer holds" shows the four computers' files,
values and trash. Where R20 and A8 leave a case open, each plausible option is its own sequence
(Option A, B, C).

## C1a. Same field, two computers, two values

| Frame | Step | What happens |
|---|---|---|
| [`C1a-1-before`](C1a-1-before.png) | 1 · Before | Desktop and Laptop each fix the year of Small Hours while apart, to different years. |
| [`C1a-2-settled`](C1a-2-settled.png) | 2 · Settled automatically | Every computer ends with Laptop's 2018, the later change; Desktop's 2019 is kept only in the listing. |
| [`C1a-3-listed`](C1a-3-listed.png) | 3 · Listed | Studio-PC lists the song with both values. Two ways to word the buttons are shown. |
| [`C1a-4-keep-laptops`](C1a-4-keep-laptops.png) | 4 · Choice: Keep Laptop's | Keep Laptop's (R20: Keep) changes no file: the listing goes on every computer, and the choice is a Change history entry that Undo reverses. |
| [`C1a-5-keep-desktops`](C1a-5-keep-desktops.png) | 5 · Choice: Keep Desktop's | Keep Desktop's (R20: the button 2019) writes 2019 on every computer, as an ordinary change that syncs; the listing goes everywhere. |

## C1b. Same field, three computers, three values

| Frame | Step | What happens |
|---|---|---|
| [`C1b-1-before`](C1b-1-before.png) | 1 · Before | Three computers set the same field to three different years, none seeing the others. |
| [`C1b-2-settled`](C1b-2-settled.png) | 2 · Settled automatically | Every computer ends with 2017, the latest of the three; how the losers are listed is open. |
| [`C1b-3-listed-option-a-pairs`](C1b-3-listed-option-a-pairs.png) | 3 · Listed, Option A | Option A: every pair of conflicting changes is its own listing: three for one song, and the first one's "Keep" keeps 2018, which is no longer the value. |
| [`C1b-4-listed-option-b-winner`](C1b-4-listed-option-b-winner.png) | 4 · Listed, Option B | Option B: only the change that won is paired with each change that lost: two listings, each with the value now. |
| [`C1b-5-listed-option-c-one`](C1b-5-listed-option-c-one.png) | 5 · Listed, Option C | Option C: one listing for the song and field, with every value and whose it is. |
| [`C1b-6-keep-media-pcs`](C1b-6-keep-media-pcs.png) | 6 · Choice: Keep Media-PC's | Option C: keeping the value that won changes no file; the listing goes everywhere. |
| [`C1b-7-keep-desktops`](C1b-7-keep-desktops.png) | 7 · Choice: Keep Desktop's | Option C: Desktop's 2019 is written everywhere, a change of its own; the listing goes. |
| [`C1b-8-keep-laptops`](C1b-8-keep-laptops.png) | 8 · Choice: Keep Laptop's | Option C: Laptop's 2018 is written everywhere; the listing goes. |
| [`C1b-9-option-a-one-choice-settles-all`](C1b-9-option-a-one-choice-settles-all.png) | 9 · Option A: a choice in one listing | Option A: choosing 2019 in the first listing is a later change of Year, so it settles all three listings at once (A8.11: a field changed after a listing settles it). |

## C1c. Same field, four computers: two agree, two differ

| Frame | Step | What happens |
|---|---|---|
| [`C1c-1-before`](C1c-1-before.png) | 1 · Before | All four set the year apart: Desktop and Media-PC both choose 2019, Laptop 2018, Studio-PC 2017. |
| [`C1c-2-settled`](C1c-2-settled.png) | 2 · Settled automatically | Every computer ends with 2019, which two of them chose. |
| [`C1c-3-listed-option-a-pairs`](C1c-3-listed-option-a-pairs.png) | 3 · Listed, Option A | Option A: six pairs, six listings, one of them between two equal values (Desktop's and Media-PC's 2019). |
| [`C1c-4-listed-option-b-winner`](C1c-4-listed-option-b-winner.png) | 4 · Listed, Option B | Option B: the winning change against each different value: two listings, the equal value not listed. |
| [`C1c-5-listed-option-c-one`](C1c-5-listed-option-c-one.png) | 5 · Listed, Option C | Option C: one listing for the song and field, the value two computers chose shown once with both names. |
| [`C1c-6-keep-2019`](C1c-6-keep-2019.png) | 6 · Choice: Keep 2019 | Option C: keeping the value that won changes no file; the listing goes. |
| [`C1c-7-keep-laptops`](C1c-7-keep-laptops.png) | 7 · Choice: Keep Laptop's | Option C: Laptop's 2018 is written everywhere. |
| [`C1c-8-keep-studio-pcs`](C1c-8-keep-studio-pcs.png) | 8 · Choice: Keep Studio-PC's | Option C: Studio-PC's own 2017 is written everywhere. |

## C1d. Two fields of one song, each set two ways in one save

| Frame | Step | What happens |
|---|---|---|
| [`C1d-1-before`](C1d-1-before.png) | 1 · Before | Desktop and Laptop each change Year and Genre of Small Hours in one save, differently. |
| [`C1d-2-settled`](C1d-2-settled.png) | 2 · Settled automatically | Every computer ends with Laptop's 2018 and Ambient. |
| [`C1d-3-listed-option-a-whole`](C1d-3-listed-option-a-whole.png) | 3 · Listed, Option A | Option A: one listing, both fields; a choice takes one computer's values for both. |
| [`C1d-4-listed-option-b-per-field`](C1d-4-listed-option-b-per-field.png) | 4 · Listed, Option B | Option B: one listing with a choice for both fields and one for each field. |
| [`C1d-5-listed-option-c-two`](C1d-5-listed-option-c-two.png) | 5 · Listed, Option C | Option C: a listing for each field, as if they had been two conflicts. |
| [`C1d-6-keep-desktops`](C1d-6-keep-desktops.png) | 6 · Choice: Keep Desktop's | Options A and B: Desktop's values for both fields are written everywhere; the listing goes. |
| [`C1d-7-desktops-year-only`](C1d-7-desktops-year-only.png) | 7 · Choice: Desktop's Year only | Option B (or C's Year listing): only Year takes Desktop's 2019; Genre stays listed until chosen. |
| [`C1d-8-keep-laptops`](C1d-8-keep-laptops.png) | 8 · Choice: Keep Laptop's | Keeping the values that won changes no file; the listing goes. |

## C1g. Two fields of one song, each set in its own save

| Frame | Step | What happens |
|---|---|---|
| [`C1g-1-before`](C1g-1-before.png) | 1 · Before | The same two fields as C1d, but each changed in its own save, at different times. |
| [`C1g-2-settled`](C1g-2-settled.png) | 2 · Settled automatically | Every computer ends with Laptop's Year and Desktop's Genre: each field has its own winner. |
| [`C1g-3-listed`](C1g-3-listed.png) | 3 · Listed | Two listings for one song, the winner of each named; no option here, A8 settles it. |
| [`C1g-4-genre-keep-laptops`](C1g-4-genre-keep-laptops.png) | 4 · Choice: Genre, Keep Laptop's | Laptop's Ambient is written everywhere; the Year listing stays until it is chosen too. |
| [`C1g-5-year-keep-desktops`](C1g-5-year-keep-desktops.png) | 5 · Choice: Year, Keep Desktop's | Desktop's 2019 is written everywhere; the Genre listing stays. |

## C1e. One field set two ways on a whole album

| Frame | Step | What happens |
|---|---|---|
| [`C1e-1-before`](C1e-1-before.png) | 1 · Before | Desktop and Laptop each set the year of a whole album, 12 songs, in one save each, differently. |
| [`C1e-2-settled`](C1e-2-settled.png) | 2 · Settled automatically | Every computer ends with 2018 on all 12 songs. |
| [`C1e-3-listed-option-a-per-song`](C1e-3-listed-option-a-per-song.png) | 3 · Listed, Option A | Option A: twelve rows under one heading, each with its own choice, and the heading's icons choose for all 12. |
| [`C1e-4-listed-option-b-album`](C1e-4-listed-option-b-album.png) | 4 · Listed, Option B | Option B: the two saves are shown as one listing for the album, one choice for all 12. |
| [`C1e-5-desktops-for-all`](C1e-5-desktops-for-all.png) | 5 · Choice: Desktop's for all 12 | Either option: Desktop's 2019 is written on all 12 songs everywhere, one change history entry; all 12 listings go. |
| [`C1e-6-option-a-one-song`](C1e-6-option-a-one-song.png) | 6 · Option A: one song's choice | Option A only: one song takes Desktop's 2019; the other 11 stay listed. |
| [`C1e-7-keep-laptops`](C1e-7-keep-laptops.png) | 7 · Choice: Keep Laptop's | Keeping the value that won changes no file; the listing goes. |

## C1f. A rating set two ways

| Frame | Step | What happens |
|---|---|---|
| [`C1f-1-before`](C1f-1-before.png) | 1 · Before | Desktop and Laptop each rate the same song while apart, differently. |
| [`C1f-2-settled`](C1f-2-settled.png) | 2 · Settled automatically | Every computer ends with Laptop's 3 stars. |
| [`C1f-3-listed`](C1f-3-listed.png) | 3 · Listed | Studio-PC lists the rating with both values. |
| [`C1f-4-keep-laptops`](C1f-4-keep-laptops.png) | 4 · Choice: Keep Laptop's | Nothing is written; the listing goes everywhere. |
| [`C1f-5-keep-desktops`](C1f-5-keep-desktops.png) | 5 · Choice: Keep Desktop's | 5 stars is written everywhere; the listing goes. |

## C2a. Two computers add different files at one path

| Frame | Step | What happens |
|---|---|---|
| [`C2a-1-before`](C2a-1-before.png) | 1 · Before | Desktop and Laptop each add a different file under the same name in the same folder. |
| [`C2a-2-settled`](C2a-2-settled.png) | 2 · Settled automatically | Every computer holds both files: Desktop's under the name, Laptop's renamed "(Laptop)". |
| [`C2a-3-listed`](C2a-3-listed.png) | 3 · Listed | Which file is "this one" isn't said by R20's words: here, the one under the plain name. |
| [`C2a-4-keep-desktops`](C2a-4-keep-desktops.png) | 4 · Choice: Keep Desktop's | Keep Desktop's (R20: Keep this one): Laptop's file goes to the trash on every computer, each its own trash; Desktop's stays. |
| [`C2a-5-keep-laptops-option-a-plain-name`](C2a-5-keep-laptops-option-a-plain-name.png) | 5 · Choice: Keep Laptop's, Option A | Option A: Desktop's file goes to every trash, and Laptop's takes the plain name back, everywhere. |
| [`C2a-6-keep-laptops-option-b-stays`](C2a-6-keep-laptops-option-b-stays.png) | 6 · Choice: Keep Laptop's, Option B | Option B: Desktop's file goes to every trash, and Laptop's keeps its "(Laptop)" name: R20 doesn't say it is renamed back. |
| [`C2a-7-keep-both`](C2a-7-keep-both.png) | 7 · Choice: Keep both | Both files stay as they are on every computer; the listing goes. |

## C2b. Three computers add three different files at one path

| Frame | Step | What happens |
|---|---|---|
| [`C2b-1-before`](C2b-1-before.png) | 1 · Before | Three computers each add a different file under one name, apart. |
| [`C2b-2-settled`](C2b-2-settled.png) | 2 · Settled automatically | Every computer holds the three files, the two later ones renamed by their computers' names. |
| [`C2b-3-listed-option-a-pairs`](C2b-3-listed-option-a-pairs.png) | 3 · Listed, Option A | Option A: three listings for one song, one per pair of files. |
| [`C2b-4-listed-option-b-one`](C2b-4-listed-option-b-one.png) | 4 · Listed, Option B | Option B: one listing with all three files; R20's "this one / the other" has no word for a third. |
| [`C2b-5-keep-desktops`](C2b-5-keep-desktops.png) | 5 · Choice: Keep Desktop's | Option B: the other two go to the trash on every computer. |
| [`C2b-6-keep-laptops`](C2b-6-keep-laptops.png) | 6 · Choice: Keep Laptop's | Option B: Desktop's and Media-PC's go to every trash; Laptop's takes the plain name (C2a's Option A for the name). |
| [`C2b-7-keep-media-pcs`](C2b-7-keep-media-pcs.png) | 7 · Choice: Keep Media-PC's | Option B: the other two go to every trash; Media-PC's takes the plain name. |
| [`C2b-8-keep-all`](C2b-8-keep-all.png) | 8 · Choice: Keep all | All three stay; the listing goes. |
| [`C2b-9-option-a-one-pair`](C2b-9-option-a-one-pair.png) | 9 · Option A: one pair chosen | Option A: choosing in the first pair trashes Laptop's file; the Desktop–Media-PC pair stays listed, and the Laptop–Media-PC pair is dropped, its file gone (open: dropped, or listed against what is left?). |

## C2c. Four computers: two add the same file, two different ones

| Frame | Step | What happens |
|---|---|---|
| [`C2c-1-before`](C2c-1-before.png) | 1 · Before | Desktop and Media-PC add the identical file; Laptop and Studio-PC each add a different one, all apart. |
| [`C2c-2-settled-option-a-earliest`](C2c-2-settled-option-a-earliest.png) | 2 · Settled, Option A | Option A: the identical file counts from its earliest add and keeps the name; the other two are renamed. |
| [`C2c-3-settled-option-b-latest`](C2c-3-settled-option-b-latest.png) | 3 · Settled, Option B | Option B: the identical file counts from its latest add, so it is renamed "(Media-PC)". |
| [`C2c-4-listed-option-a`](C2c-4-listed-option-a.png) | 4 · Listed, Option A | Option A: one listing of three files, the CD rip named for both computers that added it. |
| [`C2c-5-listed-option-b`](C2c-5-listed-option-b.png) | 5 · Listed, Option B | Option B: the same three files, but the vinyl rip under the plain name. |
| [`C2c-6-option-a-keep-desktops`](C2c-6-option-a-keep-desktops.png) | 6 · Option A: Keep Desktop's | The CD rip stays under the name; Laptop's and Studio-PC's go to every trash. |
| [`C2c-7-option-a-keep-studio-pcs`](C2c-7-option-a-keep-studio-pcs.png) | 7 · Option A: Keep Studio-PC's | The CD rip and Laptop's go to every trash; Studio-PC's takes the plain name. |
| [`C2c-8-option-a-keep-all`](C2c-8-option-a-keep-all.png) | 8 · Option A: Keep all | All three stay; the listing goes. |
| [`C2c-9-option-b-keep-media-pcs`](C2c-9-option-b-keep-media-pcs.png) | 9 · Option B: Keep Media-PC's | Option B: keeping the CD rip moves it back to the plain name; the other two go to every trash. |

## C2d. Two files at one path, then one edited on a third computer

| Frame | Step | What happens |
|---|---|---|
| [`C2d-1-before`](C2d-1-before.png) | 1 · Before | C2a's start: two different files under one name. |
| [`C2d-2-settled`](C2d-2-settled.png) | 2 · Settled automatically | Every computer holds both files; the listing waits for a choice. |
| [`C2d-3-media-pc-edits`](C2d-3-media-pc-edits.png) | 3 · Then: Media-PC edits Laptop's file | Before anyone chooses, Media-PC fixes the year of Laptop's file. |
| [`C2d-4-listed`](C2d-4-listed.png) | 4 · Listed | The edit reaches every computer; the listing shows Laptop's file with Media-PC's year. |
| [`C2d-5-keep-desktops-edit-seen`](C2d-5-keep-desktops-edit-seen.png) | 5 · Choice: Keep Desktop's, the edit seen | Studio-PC had the edit when it chose, so the trash comes after it: Laptop's file, edit and all, goes to every trash. |
| [`C2d-6-keep-desktops-edit-unseen`](C2d-6-keep-desktops-edit-unseen.png) | 6 · Choice: Keep Desktop's, the edit not yet seen | Had Studio-PC chosen before the edit reached it, its trash and the edit would be made apart: the edit wins (C4): the file comes back with it, each trash keeping its copy, and a new listing asks. |
| [`C2d-7-keep-laptops`](C2d-7-keep-laptops.png) | 7 · Choice: Keep Laptop's | Desktop's file goes to every trash; Laptop's, with Media-PC's 2021, takes the plain name (C2a's Option A). |
| [`C2d-8-keep-both`](C2d-8-keep-both.png) | 8 · Choice: Keep both | Both stay, the edit with Laptop's file. |

## C3a. Moved two ways on two computers

| Frame | Step | What happens |
|---|---|---|
| [`C3a-1-before`](C3a-1-before.png) | 1 · Before | Desktop and Laptop each move the same song to a different folder, apart. |
| [`C3a-2-settled`](C3a-2-settled.png) | 2 · Settled automatically | Every computer ends with the song in Laptop's folder. |
| [`C3a-3-listed`](C3a-3-listed.png) | 3 · Listed | Studio-PC lists both places. |
| [`C3a-4-keep-laptops`](C3a-4-keep-laptops.png) | 4 · Choice: Keep Laptop's | Keep Laptop's (R20: Keep): nothing moves; the listing goes. |
| [`C3a-5-keep-desktops`](C3a-5-keep-desktops.png) | 5 · Choice: Keep Desktop's | Keep Desktop's (R20: Use the other place): the song moves to Singles on every computer. |

## C3b. Moved three ways on three computers

| Frame | Step | What happens |
|---|---|---|
| [`C3b-1-before`](C3b-1-before.png) | 1 · Before | Three computers move the same song to three places, apart. |
| [`C3b-2-settled`](C3b-2-settled.png) | 2 · Settled automatically | Every computer ends with the song in Favourites. |
| [`C3b-3-listed-option-a-pairs`](C3b-3-listed-option-a-pairs.png) | 3 · Listed, Option A | Option A: three listings; in the first, "Keep" keeps a place the song is no longer in. |
| [`C3b-4-listed-option-b-one`](C3b-4-listed-option-b-one.png) | 4 · Listed, Option B | Option B: one listing with the three places and whose each is. |
| [`C3b-5-keep-media-pcs`](C3b-5-keep-media-pcs.png) | 5 · Choice: Keep Media-PC's | Nothing moves; the listing goes. |
| [`C3b-6-keep-desktops`](C3b-6-keep-desktops.png) | 6 · Choice: Keep Desktop's | The song moves to Singles everywhere. |
| [`C3b-7-keep-laptops`](C3b-7-keep-laptops.png) | 7 · Choice: Keep Laptop's | The song moves to Glass Harbor (2019) everywhere. |

## C3c. Moved on one, while another adds a different file at the destination

| Frame | Step | What happens |
|---|---|---|
| [`C3c-1-before`](C3c-1-before.png) | 1 · Before | Desktop moves the album version into Singles while Laptop adds the single edit under that very name. |
| [`C3c-2-settled-option-a-later-renamed`](C3c-2-settled-option-a-later-renamed.png) | 2 · Settled, Option A | Option A: both files in Singles, Laptop's (the later) renamed "(Laptop)". |
| [`C3c-3-settled-option-b-move-renamed`](C3c-3-settled-option-b-move-renamed.png) | 3 · Settled, Option B | Option B: Laptop's file keeps the name; Desktop's moved song is renamed. |
| [`C3c-4-settled-option-c-move-undone`](C3c-4-settled-option-c-move-undone.png) | 4 · Settled, Option C | Option C: Desktop's move is undone everywhere; a listing says why. |
| [`C3c-5-listed-option-a`](C3c-5-listed-option-a.png) | 5 · Listed, Option A | Option A: listed as two files for one song. |
| [`C3c-6-listed-option-b`](C3c-6-listed-option-b.png) | 6 · Listed, Option B | Option B: listed as two files, the moved one renamed. |
| [`C3c-7-listed-option-c`](C3c-7-listed-option-c.png) | 7 · Listed, Option C | Option C: listed as a move that couldn't be made (a new kind of listing). |
| [`C3c-8-option-a-keep-desktops`](C3c-8-option-a-keep-desktops.png) | 8 · Option A: Keep Desktop's | Laptop's single edit goes to every trash; the moved song stays in Singles. |
| [`C3c-9-option-a-keep-laptops`](C3c-9-option-a-keep-laptops.png) | 9 · Option A: Keep Laptop's | The album version goes to every trash (it is gone from the album too); the single takes the name. |
| [`C3c-10-option-a-keep-both`](C3c-10-option-a-keep-both.png) | 10 · Option A: Keep both | Both stay in Singles; the listing goes. |

## C4a. Moved to the trash on one, edited on another

| Frame | Step | What happens |
|---|---|---|
| [`C4a-1-before`](C4a-1-before.png) | 1 · Before | Desktop moves Small Hours to its trash while Laptop fixes its year, apart. |
| [`C4a-2-settled`](C4a-2-settled.png) | 2 · Settled automatically | The song stays everywhere with Laptop's year; Desktop gets it back, and its trash keeps the old copy. |
| [`C4a-3-listed`](C4a-3-listed.png) | 3 · Listed | Studio-PC lists it: Keep, or Move to trash everywhere. |
| [`C4a-4-keep`](C4a-4-keep.png) | 4 · Choice: Keep | The song stays with the edit; the listing goes. |
| [`C4a-5-move-to-trash`](C4a-5-move-to-trash.png) | 5 · Choice: Move to trash | Each computer moves the song, edit and all, to its own trash; Desktop's trash then holds both copies. |

## C4b. Trash on one, conflicting edits on two others

| Frame | Step | What happens |
|---|---|---|
| [`C4b-1-before`](C4b-1-before.png) | 1 · Before | Desktop trashes the song while Laptop and Media-PC set its year differently, all apart. |
| [`C4b-2-settled`](C4b-2-settled.png) | 2 · Settled automatically | The song stays everywhere with Media-PC's 2017; Desktop gets it back. |
| [`C4b-3-listed-option-a-pairs`](C4b-3-listed-option-a-pairs.png) | 3 · Listed, Option A | Option A: three listings for one song: two trash-against-edit and one edit-against-edit. |
| [`C4b-4-listed-option-b-one`](C4b-4-listed-option-b-one.png) | 4 · Listed, Option B | Option B: one listing with the trash and both edits. |
| [`C4b-5-option-b-keep-media-pcs`](C4b-5-option-b-keep-media-pcs.png) | 5 · Option B: Keep Media-PC's | Nothing is written; the listing goes. |
| [`C4b-6-option-b-keep-laptops`](C4b-6-option-b-keep-laptops.png) | 6 · Option B: Keep Laptop's | 2018 is written everywhere; the song stays. |
| [`C4b-7-option-b-move-to-trash`](C4b-7-option-b-move-to-trash.png) | 7 · Option B: Move to trash | The song goes to every computer's trash, as Desktop first wanted. |
| [`C4b-8-option-a-move-to-trash`](C4b-8-option-a-move-to-trash.png) | 8 · Option A: Move to trash in one listing | Option A: a trash made after both edits settles all three listings (open: or do the other two stay, about a song now in every trash?). |

## C4c. Trash on two computers, an edit on a third

| Frame | Step | What happens |
|---|---|---|
| [`C4c-1-before`](C4c-1-before.png) | 1 · Before | Desktop and Media-PC both trash the song while Laptop edits it, apart. |
| [`C4c-2-settled`](C4c-2-settled.png) | 2 · Settled automatically | The song stays everywhere; both computers that trashed it get it back. |
| [`C4c-3-listed-option-a-pairs`](C4c-3-listed-option-a-pairs.png) | 3 · Listed, Option A | Option A: two listings, one per trash. |
| [`C4c-4-listed-option-b-one`](C4c-4-listed-option-b-one.png) | 4 · Listed, Option B | Option B: one listing naming both computers that trashed it. |
| [`C4c-5-keep`](C4c-5-keep.png) | 5 · Choice: Keep | The song stays; the listing (or both, Option A) goes. |
| [`C4c-6-move-to-trash`](C4c-6-move-to-trash.png) | 6 · Choice: Move to trash | Every computer's trash gets the song; Desktop's and Media-PC's then hold two copies each. |
| [`C4c-7-option-a-keep-one`](C4c-7-option-a-keep-one.png) | 7 · Option A: Keep in one listing | Option A: Keep settles its own pair only (no file changes, so nothing later settles the other): Media-PC's listing stays. |

## C4d. Moved to the trash on one, moved on another

| Frame | Step | What happens |
|---|---|---|
| [`C4d-1-before`](C4d-1-before.png) | 1 · Before | Desktop trashes the song while Laptop moves it. |
| [`C4d-2-settled`](C4d-2-settled.png) | 2 · Settled automatically | The song stays everywhere in Laptop's new place. |
| [`C4d-3-listed`](C4d-3-listed.png) | 3 · Listed | R20's heading says "edited"; for a move it could say "moved". |
| [`C4d-4-keep`](C4d-4-keep.png) | 4 · Choice: Keep | The song stays in Singles; the listing goes. |
| [`C4d-5-move-to-trash`](C4d-5-move-to-trash.png) | 5 · Choice: Move to trash | Every computer's trash gets the song from Singles. |

## C4e. Moved to the trash on one, its audio replaced on another

| Frame | Step | What happens |
|---|---|---|
| [`C4e-1-before`](C4e-1-before.png) | 1 · Before | Desktop trashes the song while Laptop replaces its audio with a better rip, which puts the old file in Laptop's trash. |
| [`C4e-2-settled`](C4e-2-settled.png) | 2 · Settled automatically | Every computer ends with the FLAC rip; every trash has the old MP3. |
| [`C4e-3-listed`](C4e-3-listed.png) | 3 · Listed | Studio-PC lists it: Keep, or Move to trash everywhere. |
| [`C4e-4-keep`](C4e-4-keep.png) | 4 · Choice: Keep | The FLAC rip stays; the listing goes. |
| [`C4e-5-move-to-trash`](C4e-5-move-to-trash.png) | 5 · Choice: Move to trash | The FLAC rip goes to every trash too; each trash then holds both rips. |

## C5a. One song changed and moved two ways at once

| Frame | Step | What happens |
|---|---|---|
| [`C5a-1-before`](C5a-1-before.png) | 1 · Before | Desktop and Laptop each change the year and move the song, differently. |
| [`C5a-2-settled`](C5a-2-settled.png) | 2 · Settled automatically | Every computer ends with Laptop's year, in Laptop's folder. |
| [`C5a-3-listed`](C5a-3-listed.png) | 3 · Listed | Two listings name the same song; each is chosen apart, in either order. |
| [`C5a-4-order-1-year-first`](C5a-4-order-1-year-first.png) | 4 · Order 1: the year first | Desktop's 2019 is written everywhere; the place stays listed. |
| [`C5a-5-order-1-then-place`](C5a-5-order-1-then-place.png) | 5 · Order 1: then the place | The song moves to Singles everywhere; nothing is left to settle. |
| [`C5a-6-order-2-place-first`](C5a-6-order-2-place-first.png) | 6 · Order 2: the place first | The song moves to Singles everywhere; the year stays listed. |
| [`C5a-7-order-2-then-year`](C5a-7-order-2-then-year.png) | 7 · Order 2: then the year | The same end as Order 1: 2019, in Singles. |

## C5b. One listing settled two ways on two computers while apart

| Frame | Step | What happens |
|---|---|---|
| [`C5b-1-listed`](C5b-1-listed.png) | 1 · Before: listed | C1a's listing (Laptop's 2018 won, Desktop's 2019 listed) is on every computer; Media-PC is away from the others. |
| [`C5b-2-studio-pc-keeps-desktops`](C5b-2-studio-pc-keeps-desktops.png) | 2 · Apart: Studio-PC keeps Desktop's | Studio-PC chooses Desktop's 2019; Desktop and Laptop get it; Media-PC, away, doesn't. |
| [`C5b-3-media-pc-keeps-laptops`](C5b-3-media-pc-keeps-laptops.png) | 3 · Apart: Media-PC keeps Laptop's | Media-PC, still away, chooses Laptop's 2018 at 11:03. |
| [`C5b-4-settled`](C5b-4-settled.png) | 4 · Settled automatically | When Media-PC is back, its later choice, 2018, stands everywhere. |
| [`C5b-5-listed`](C5b-5-listed.png) | 5 · Listed again | Listed again: now between the two choices, Studio-PC's 2019 and Media-PC's 2018. |
| [`C5b-6-keep-media-pcs`](C5b-6-keep-media-pcs.png) | 6 · Choice: Keep Media-PC's | Nothing is written; the listing goes. |
| [`C5b-7-keep-studio-pcs`](C5b-7-keep-studio-pcs.png) | 7 · Choice: Keep Studio-PC's | 2019 is written everywhere; the listing goes. |

## C5c. A listing settled while one computer is away with its own edit

| Frame | Step | What happens |
|---|---|---|
| [`C5c-1-listed`](C5c-1-listed.png) | 1 · Before: listed | C1a's listing on Studio-PC; Media-PC went away after getting Laptop's 2018. |
| [`C5c-2-keep-desktops-while-away`](C5c-2-keep-desktops-while-away.png) | 2 · Choice while Media-PC is away | Studio-PC chooses Desktop's 2019 at 11:00; the computers it can reach get it. |
| [`C5c-3-media-pc-edits`](C5c-3-media-pc-edits.png) | 3 · Meanwhile, on Media-PC | Media-PC, still away, sets the year to 2017 at 11:05. |
| [`C5c-4-settled`](C5c-4-settled.png) | 4 · Settled automatically | When Media-PC is back, its later edit, 2017, stands everywhere; Studio-PC's choice is listed against it. |
| [`C5c-5-listed`](C5c-5-listed.png) | 5 · Listed | Changed on two computers: Media-PC's 2017 now, Studio-PC's chosen 2019 as the other value. |
| [`C5c-6-keep-media-pcs`](C5c-6-keep-media-pcs.png) | 6 · Choice: Keep Media-PC's | 2017 stays; the listing goes. |
| [`C5c-7-keep-studio-pcs`](C5c-7-keep-studio-pcs.png) | 7 · Choice: Keep Studio-PC's | 2019 is written everywhere again; the listing goes. |

## C6. The first pairing: songs that differ

| Frame | Step | What happens |
|---|---|---|
| [`C6-1-before`](C6-1-before.png) | 1 · Before | Two libraries set up apart are paired; three songs match by sound but differ in tags, place or both. |
| [`C6-2-settled`](C6-2-settled.png) | 2 · Settled automatically | The songs only one side had are sent; the three that differ stay as each computer had them. |
| [`C6-3-listed-option-a-short`](C6-3-listed-option-a-short.png) | 3 · Listed, Option A | Option A: icon buttons for all at the heading, the tooltip "Use Desktop's for all 3" (L41 draws them as short text buttons). |
| [`C6-4-listed-option-b-long`](C6-4-listed-option-b-long.png) | 4 · Listed, Option B | Option B: R20's long labels as the heading's buttons; shown under the listing, as they don't fit its heading. |
| [`C6-5-per-song-signal-fires-laptops`](C6-5-per-song-signal-fires-laptops.png) | 5 · Per song: Signal Fires, Laptop's | Signal Fires takes Laptop's 2021 on Desktop too, and syncs from now on. |
| [`C6-6-per-field-neap-tide-title`](C6-6-per-field-neap-tide-title.png) | 6 · Per field: Neap Tide's title | Only the title is settled, Desktop's "Neap Tide"; its place still differs and stays listed, its row now only Place. |
| [`C6-7-for-all-desktops`](C6-7-for-all-desktops.png) | 7 · For all: Desktop's | Laptop takes Desktop's values and places for all three: its files are retagged and moved; nothing goes to a trash. |
| [`C6-8-for-all-laptops`](C6-8-for-all-laptops.png) | 8 · For all: Laptop's | Desktop takes Laptop's values and places for all three. |

# Tests for Poly

`python -m lab.poly check` plays all sets with the current app and compares them with `baseline/poly.json`. Every set is played in Chromatic (no strings given); where a preset makes sense, once more with the strings of the instrument given (`... as a preset`).

## The truth

The passages are laid together from single recorded notes. So it is known every 20 ms which tones sound, how high, how loud, and how many of their lines stand clear of everything else. How high each recorded note is was measured once, alone and in quiet, by the Mono engine of app 0.2.1; the readings are kept in `lab/poly/pitches.npz`, so the truth does not move when the engine changes. Notes whose reading made no sense were left out. Tones 40 cents apart or less are one: they cannot be told apart, and need not be.

For real playing (`gsdev`, `gsseal`, `techseal`) the truth was measured in the sound of each string, see [poly-strums.md](poly-strums.md). No engine was asked there.

## The score

- **missed**: of the time in which a tone must be heard, the % in which nothing is shown within 45 cents of it. A tone must be heard when at least two of its lines stand clear, one of them its own, when it is no more than 30 dB below the loudest, and when it began more than 0.25 s ago.
- **false**: time of shown tones that lie nowhere within 45 cents of anything that sounded in the last 0.35 s, for 100 of the time of audible tones. A second shown tone at one true tone is false too.
- **cost** = missed + false. Both are equally bad.
- **off**: % of the time of rightly shown tones in which the pitch is more than 10 cents beside the truth.
- **first**: from the last stroke of a string to the first shown tone within 15 cents, median, ms.
- **cannot**: how often tones are shown that sound alone cannot tell, because every line of theirs lies on a harmonic of another tone. Counted neither as missed nor as false.
- A string of a preset that is shown as sounding with unknown height is taken at its word: right if that string sounds, false if it does not.

## Sets

| Name | What |
|---|---|
| `sums` | strums, two to four strings, one alone, soft ones added to ringing ones, turned, damped, a room with nobody playing; all kinds of tunings and instruments |
| `sessions` | the same mixed, 16 s each |
| `plays` | accompaniments: chords that change. No preset fits |
| `hands` | with pick and nail, thumps of the body, strokes on damped strings |
| `bells` | only marimba, kalimba and hang: tones with hardly any harmonics. Glasses, chimes, vibraphone and mbira are in the `new_` sets |
| `pegs` | strings turned by 25 to 700 cents, slides, whole tunings |
| `middle` | listening begins 0.3 to 1.5 s after the first stroke |
| `new_sums`, `new_sessions`, `new_plays` | the first three with instruments that nothing was taught with. Until 0.2.2-dev1 nothing was chosen by them either; the second stages of dev2 and dev3 were chosen with `new_plays` among the sets |
| `stopped`, `tuned` | since 0.2.2-dev2: the hand stops some strings and others ring on; all strings within 1.5 cents of where they belong |
| `picked`, `new_picked` | since 0.3.0: strings plucked one after another, up, down or in any order, all left to ring; the second with instruments that nothing was taught with |
| `gsdev`, `gsseal` | real accompaniments on an acoustic guitar, 30 + 30 (GuitarSet). 36 more, `gsnew1` and `gsnew2`, lie on the owner's computer in `../audio/lab/next/sealed` since 2026-12-29 |
| `techseal` | real chords on electric guitars, 16 (Guitar-TECHS) |
| `ustrum` | six strums of the owner; only on the owner's computer |

`passages.py` holds the recipes; its docstring names all kinds and switches. A new recipe is one line. `t1` to `t8` and `t10` to `t12` are the passages to teach with; their instruments never occur in the test sets.

`python -m lab.poly clips <name> <set>` lists the clips in which most goes wrong; with the name of a clip added it prints its strokes and everything that is missed or false in it. The results lie in `DATA/poly/out/<name>/<set>.txt` (and `<name>.preset`), a line for each clip: its name, then for every hop `samples heard@centre of the look:hertz~sure/...`; `~` at the end of a tone: its pitch is not known; hertz below 0: so says the string with this target; `-`: nothing.

## Baseline (0.3.1)

missed / false (cost), first light in ms. Against 0.3.0 the mean cost of the 18 sets in Chromatic went from 11.6 to 8.8, that of the 12 as a preset from 9.5 to 6.8. Worse: `pegs` in Chromatic (7.8 to 8.8, false 2.6 to 4.8: strings that are turned, open.md C28), and `hands` as a preset by 0.1. The figures of 0.3.0 and 0.2.1 are in the history of `baseline/`. `stopped`, `tuned`, `picked` and `new_picked` are in the baseline since 0.3.0.

| | Chromatic | as a preset |
|---|---|---|
| sums | 6.7 / 2.8 (9.5) 122 | 2.0 / 1.7 (3.7) 112 |
| sessions | 6.0 / 1.4 (7.4) 102 | 2.9 / 1.0 (3.8) 76 |
| plays | 2.3 / 2.1 (4.5) 20 | |
| hands | 4.3 / 2.3 (6.6) 117 | 1.7 / 1.1 (2.8) 108 |
| bells | 17.9 / 3.1 (21.0) 152 | 6.3 / 1.2 (7.5) 129 |
| pegs | 4.0 / 4.8 (8.8) 105 | 14.2 / 2.1 (16.4) 89 |
| middle | 19.4 / 1.1 (20.5) 78 | 16.5 / 2.8 (19.3) 74 |
| stopped | 3.7 / 3.3 (7.1) 106 | 2.4 / 4.1 (6.5) 101 |
| tuned | 3.6 / 2.9 (6.5) 112 | 1.8 / 1.1 (2.8) 107 |
| picked | 3.6 / 1.1 (4.7) 74 | 1.6 / 1.8 (3.4) 72 |
| new_sums | 11.1 / 1.7 (12.7) 129 | 2.9 / 1.3 (4.2) 121 |
| new_sessions | 7.4 / 3.5 (10.9) 108 | 2.4 / 2.0 (4.4) 97 |
| new_plays | 6.8 / 2.6 (9.4) 93 | |
| new_picked | 7.3 / 1.5 (8.8) 99 | 5.3 / 1.9 (7.1) 90 |
| gsdev | 5.5 / 1.9 (7.4) 101 | |
| gsseal | 3.9 / 2.7 (6.6) 90 | |
| techseal | 2.1 / 2.0 (4.1) 95 | |
| ustrum | 1.5 / 0.3 (1.8) 82 | |

The two columns cannot be compared line by line: a preset is asked only about passages in which nothing but its own strings sounds. In `pegs` many strings are turned further than the 120 cents in which a preset looks for them.

## Long sittings

All sets above start a new engine for every clip. The app does not: somebody tunes a guitar, plays, takes up a kalimba. `python -m lab.poly.sittings` lays passages one behind another through one engine; its docstring says how they are made. Compare the columns with a fresh engine for every piece as well: an engine that has listened for minutes should be better, not worse.

| missed / false (cost) | what | 0.2.1 | 0.2.2-dev1 | 0.2.2-dev3 | 0.3.0 |
|---|---|---|---|---|---|
| p1 runs | sparse playing, each instrument 48 s, then the next | 9.1 / 1.9 (11.1) | 5.7 / 2.3 (8.0) | 5.4 / 1.9 (7.3) | 5.5 / 1.8 (7.3) |
| p1 change | another instrument every 16 s | 10.0 / 1.6 (11.5) | 7.3 / 2.0 (9.3) | 6.9 / 1.6 (8.5) | 7.4 / 1.4 (8.8) |
| ps1 runs | chords, then strings that ring | 8.3 / 2.0 (10.2) | 6.1 / 1.9 (8.0) | 5.7 / 1.5 (7.2) | 5.8 / 1.5 (7.3) |
| tu1 runs | all strings tuned, then played | 5.1 / 1.4 (6.5) | 3.2 / 1.7 (5.0) | 3.7 / 1.5 (5.2) | 3.7 / 1.0 (4.7) |
| pl1 runs | accompaniments | 4.3 / 4.1 (8.5) | 4.2 / 2.9 (7.1) | 3.4 / 2.3 (5.7) | 3.8 / 2.0 (5.7) |
| gsdev runs | real accompaniments, three sittings each | 7.4 / 4.5 (11.9) | 8.2 / 3.3 (11.5) | 6.6 / 3.4 (10.0) | 7.2 / 3.2 (10.4) |
| gsseal runs | | 5.6 / 5.4 (11.0) | 5.7 / 4.1 (9.8) | 4.7 / 4.6 (9.2) | 5.0 / 4.3 (9.3) |
| techseal runs | | 3.3 / 1.4 (4.7) | 3.1 / 2.0 (5.0) | 2.6 / 1.7 (4.3) | 2.8 / 2.0 (4.8) |
| **p9 runs** (sealed until 2026-12-28) | as p1, other instruments | 12.6 / 2.0 (14.6) | 8.1 / 2.6 (10.7) | | |
| p9 change / fresh | | 16.1 / 14.0 | 13.1 / 12.4 | | |
| ps9, tu9, pl9 runs | | 14.6, 12.4, 13.0 | 12.1, 9.7, 12.8 | | |

Rooms with a hum decide the false tones: look at them apart, and look at the last figure of `score`, the seconds in which a wrong tone stood that stood for more than 3 s of a sitting. `humps1` and `humpl1` are rooms that all hum. Six rooms are six samples, not two hundred: draw the instruments, not the pieces, for an interval.

## Each guitar for itself (since 0.3.0)

A mean over all sets hides a fault of one instrument: 0.2.2-dev3 was as good as the version before on the whole, better on the electric guitar and worse on the classical one. So look at the two of them apart, in the same scenes: open strings one after another, chords that change, strings muted one by one, one string again and again, a quiet guitar in a humming room. `picked` and `new_picked` hold the first of these for all kinds of instruments. The scripts for the scenes themselves are not in this repository yet; on the owner's computer they lie in `../audio/lab/ear` (`tools/guit.py`, `tools/seal5.py`, `review-lean/scen2.py`, `review-lean/mkarp.py`).

Sealed clips for these scenes, 70 for each guitar, new seeds, opened once after the choice (2026-12-29). Cost, in brackets the difference to dev3 with 95 %:

| | 0.2.1 | 0.2.2-dev3 | 0.3.0 |
|---|---|---|---|
| classical guitar, everything | 8.2 | 8.5 | **6.3** (-2.2 [-3.3 -1.2]) |
| only open strings one after another | 3.6 | 7.2 | **4.1** (-3.1 [-4.7 -1.7]) |
| rounds in which the lowest one was dark for half a second: E A D G B E, drop D | 2 of 36, 4 of 30 | 7, 11 | **0, 9** |
| electric guitar, everything | 9.3 | 4.9 | 5.3 (+0.4 [-0.1 +0.9]) |
| only open strings one after another | 4.7 | 3.8 | 3.9 (+0.1 [-0.4 +0.7]) |

## The sealed test of 0.3.1-dev1 (2026-12-29)

Marks first, then the sounds, then the last choice; opened once. missed / false (cost), the difference to 0.3.0 with 95 %:

| | what | 0.3.0 | 0.3.1-dev1 | |
|---|---|---|---|---|
| gsnew1, gsnew2 | 36 real accompaniments of GuitarSet drawn by lot, never used before; truth measured as for `gsdev` | 5.3 / 4.3 (9.6) | **4.1 / 3.1 (7.1)** | -2.5 [-3.4 -1.8] |
| s9 classical | the scenes of "each guitar for itself", new seeds, 70 clips | 3.5 / 3.1 (6.6) | **3.6 / 1.8 (5.4)** | -1.2 [-2.2 -0.3] |
| s9 electric | the same | 2.4 / 4.1 (6.5) | **1.3 / 2.5 (3.8)** | -2.7 [-3.8 -1.7] |
| q9sums, q9sess, q9plays, q9hands | as sums, sessions, plays, hands; seeds 9511 to 9514 | 17.3, 10.7, 7.3, 12.5 | 15.4, 9.9, 6.9, 12.5 | -1.9 [-3.4 -0.3], -0.8, -0.5, 0.0 |
| q9pegs, q9stop, q9tuned, q9pick | as pegs, stopped, tuned, picked; seeds 9515, 9521, 9531, 9541 | 8.2, 6.9, 14.7, 7.8 | 7.9, 6.4, 13.9, 8.8 | -0.3, -0.6, -0.9, +1.0 [-0.9 +3.7] |
| p7 runs, change; ps7, tu7, pl7 runs | long sittings; seeds 9701 to 9704 | 9.0, 12.5; 9.5, 11.7, 9.7 | 8.6, 12.1; 9.6, 11.6, 7.7 | -0.4, -0.4; +0.1, -0.1, -2.0 [-2.9 -1.2] |

The mean of the eight made sets (-0.48) missed its mark (-0.7), the others were met. These sounds are open now.

## The sealed test of 0.2.2-dev2 (2026-12-28)

Marks and engine were fixed first, then the passages were made (instruments of the kind `test`, new seeds) and opened once. Cost, in brackets the difference to dev1 with 95 %:

| | what | 0.2.1 | dev1 | dev2 as it was then | dev2 as built | dev3 |
|---|---|---|---|---|---|---|
| p8 runs / change / fresh | as p1 | 13.2 / 15.2 / 13.2 | 10.1 / 13.0 / 12.0 | 9.0 / 11.7 / 10.7 | 8.9 / 11.5 / 10.6 | 9.0 / 11.4 / 10.2 |
| ps8, tu8 runs | as ps1, tu1 | 14.0, 7.3 | 12.7, 5.9 | 10.6, 4.9 | 10.8, 5.0 | 10.8, 5.8 |
| pl8 runs | as pl1 | 11.2 | 10.0 | 9.8 (-0.3 [-3.8 +3.9]) | 7.4 (-2.6 [-4.6 -1.1]) | 7.6 (-2.4 [-4.4 -0.9]) |
| s8sums, s8sess, s8plays | as sums, sessions, plays | 20.7, 17.4, 10.3 | 18.4, 14.7, 9.0 | 15.6, 11.3, 5.8 | 15.6, 11.1, 5.8 | 14.1, 9.5, 6.7 |
| s8hands, s8pegs | as hands, pegs | 19.2, 7.8 | 16.1, 8.0 | 16.1, 7.3 | 16.1, 7.6 | 14.4, 8.1 |
| h8 | as stopped | 14.2 | 13.4 | 12.5 (-1.0 [-3.2 +1.0]) | 11.5 (-1.9 [-4.2 +0.1]) | 11.3 (-2.2 [-5.1 +0.4]) |
| i8 | as tuned | 13.7 | 13.4 | 10.9 | 10.8 | 10.6 |
| **mean, against dev1 and 0.2.1** | | | | **-1.6, -3.2** | -1.8, -3.4 | -2.1, -3.7 |

Only the column "as it was then" is a proof. Afterwards the code review asked for small repairs, and a hum that stood for half a minute in one room of pl8 was cured; the last two columns were played with the opened passages. Nothing in dev3 was chosen by looking at them.

- **What fell are the missed tones** (-1.5 against dev1, -3.4 against 0.2.1), not the false ones (0.0 and +0.2). By instrument, against dev1: guitar, ukulele and strumstick -0.5 [-1.0 0.0], piano -1.3, bars, glasses, chimes and mbira -4.5.
- They are new passages of known recordings: 96 to 100 % of the strokes use notes that lie in sets looked at before. Nothing was taught with them.
- Of the marks, "a third fewer false tones with stopped strings" was met on the open sets of one guitar each and missed here (4.2 to 3.5, now 2.9 per 100), and "no more false tones on real guitar than 0.2.1" was missed in two of three sets.

## Take care

- **These sets are no longer sealed.** The forms, thresholds and weights in the app were chosen by looking at `gsdev` and at sets very much like `sums`, `sessions`, `hands` and `bells`; the others have been seen as well. Expect new sound to do a little worse. For the next larger change make new passages with new seeds and instruments, write down the marks beforehand, and open them once.
- **Fix the marks before you measure**, and decide with all sets, not with the one that improved.
- About a quarter of the false tones in the sums are really in the recordings: open strings that ring along, a tone of a piano's frame.
- `cost` moves by about half a point by chance (sets of 30 to 100 clips). `check` therefore reports only changes above 0.5; look closer at anything near it.
- Compare engines at equal misses. A single threshold makes one look better than it is.
- A test with only one kind of wrong question teaches the wrong thing: silent strings between sounding ones, empty places and real octaves all have to occur.

## The sealed test of 0.3.1-dev3 (2026-12-30)

Marks first, then the sounds, then the last choice; opened once. missed / false (cost), the difference to 0.3.1-dev2 with 95 %. Seeds 10511 to 10515, 10521, 10531, 10541, 10551, instruments of the kind `test`, recipes as the names say (`s10bells`: bars and tines only, with pick and thumps), on the owner's computer in `../audio/lab/anew/tools/sealed10.py`.

| | clips | 0.3.1-dev2 | 0.3.1-dev3 | | 0.3.0 |
|---|---|---|---|---|---|
| s10sums | 295 | 12.7 / 2.5 (15.2) | **10.3 / 2.4 (12.7)** | -2.4 [-3.8 -1.1] | 16.4 |
| s10sess | 30 | 12.3 / 3.2 (15.5) | 10.6 / 3.3 (13.9) | -1.7 [-4.2 +0.5] | 16.5 |
| s10plays | 22 | 4.4 / 3.1 (7.5) | 4.4 / 3.3 (7.7) | +0.2 [-1.0 +1.3] | 9.0 |
| s10hands | 90 | 8.1 / 1.8 (9.9) | **7.1 / 1.9 (8.9)** | -1.0 [-2.1 -0.1] | 13.8 |
| s10pegs | 42 | 7.5 / 3.3 (10.9) | 6.4 / 5.0 (11.4) | +0.6 [-0.8 +2.3] | 9.8 |
| s10stop | 36 | 6.8 / 1.9 (8.8) | 6.4 / 1.9 (8.3) | -0.5 [-2.3 +1.1] | 8.9 |
| s10tuned | 142 | 10.3 / 1.9 (12.2) | 9.0 / 2.7 (11.6) | -0.5 [-1.9 +1.1] | 14.8 |
| s10pick | 30 | 5.5 / 1.6 (7.0) | 4.7 / 1.8 (6.5) | -0.5 [-2.3 +0.8] | 8.0 |
| s10bells | 101 | 31.3 / 5.4 (36.7) | **19.0 / 9.7 (28.7)** | -8.0 [-12.8 -0.9] | 31.0 |
| all | 788 | 11.2 / 2.6 (13.8) | **8.9 / 3.2 (12.1)** | -1.7 [-2.4 -0.9] | 14.6 |

The q9 sets and the 35 real accompaniments of the test before (nobody had chosen by them) once more: 9.5 / 2.3 (11.8) to **8.3 / 2.4 (10.8)**, -1.0 [-1.6 -0.5], and 4.3 / 2.8 (7.0) to **4.0 / 2.4 (6.4)**, -0.6 [-1.0 -0.2]. No set and no instrument is proven worse. These sounds are open now.

## The sealed test of 0.3.1-dev4 (2026-12-30), presets

Marks first, then the sounds, then the last choice; opened once. Every clip is played with its strings as the preset. missed / false (cost), the difference to 0.3.1-dev3 with 95 %. Seeds 11511 to 11581, instruments of the kind `test` (`s11eg`: the electric guitar and others of the kind `dev`), on the owner's computer in `../audio/lab/one/tools/sealed11.py`.

| | clips | 0.3.1-dev3 | 0.3.1-dev4 | | 0.3.0 |
|---|---|---|---|---|---|
| s11sums | 288 | 3.1 / 2.9 (6.0) | 3.3 / 2.3 (5.6) | -0.4 [-1.5 +0.6] | 6.4 |
| s11sess | 29 | 2.6 / 1.7 (4.3) | 4.1 / 1.1 (5.2) | +1.0 [-0.6 +2.6] | 4.8 |
| s11hands | 113 | 1.2 / 2.6 (3.8) | 1.8 / 1.1 (2.9) | -0.9 [-2.2 +0.4] | 3.9 |
| s11pegs | 62 | 15.2 / 3.8 (19.0) | **14.9 / 1.1 (16.0)** | -3.0 [-5.4 -0.9] | 18.9 |
| s11stop | 34 | 0.8 / 3.2 (4.0) | 2.0 / 0.9 (3.0) | -1.0 [-3.8 +1.4] | 4.1 |
| s11tuned | 152 | 2.4 / 2.9 (5.3) | 2.5 / 1.5 (4.0) | -1.3 [-2.9 +0.3] | 5.3 |
| s11pick | 33 | 1.6 / 3.4 (5.0) | **1.2 / 1.7 (2.9)** | -2.1 [-3.5 -0.9] | 5.2 |
| s11bells | 128 | 6.7 / 3.2 (9.8) | 12.1 / 2.0 (14.0), **worse** | +4.2 [+0.6 +8.7] | 10.1 |
| s11mid | 55 | 33.8 / 1.4 (35.2) | **23.9 / 0.1 (24.0)** | -11.1 [-16.9 -7.1] | 35.2 |
| s11phone | 103 | 9.8 / 1.0 (10.8) | 9.4 / 1.1 (10.4) | -0.4 [-1.8 +1.1] | 11.0 |
| s11eg | 129 | 2.0 / 5.9 (7.9) | **1.7 / 1.9 (3.5)** | -4.3 [-6.0 -2.9] | 8.4 |
| all | 1,126 | 4.7 / 3.4 (8.1) | **4.9 / 1.6 (6.5)** | -1.6 [-2.2 -0.9] | 8.4 |

What fell are the false strings, by half; as many are missed as before. By instrument, proven better: electric guitar 7.1 to 2.2, classical guitar 7.7 to 5.3, bass 7.8 to 3.1, ukulele 4.0 to 1.9, harp 8.5 to 4.3, two pianos 6.7 to 6.0 and 5.3 to 2.6, glasses 11.5 to 4.4, dan tranh 17.5 to 11.3. Proven worse: **mbira 22.4 to 27.8**, which is what lies behind `s11bells` (tried.md, "one listener instead of two"). These sounds are open now.

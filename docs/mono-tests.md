# Tests for Mono

`python -m lab.mono check` plays all sets with the current app and compares them with `baseline/mono.json`. `play <name>` and `score <name> <name>` show several versions side by side. Everything is played in Chromatic. `native`, `dawn`, `strings`, `fresh`, `tune` and half of `seq` go in as they were recorded; the others are quiet and go through the microphone path of the app. Since 0.3.1-dev2 that path only multiplies, and the figures are what the app does. **Before, they were not:** the gain of the app gave way to loud sound, and through it a ringing string was shown instead of the plucked one for 2.9 % of the time in `strings`, not 0.2 (tried.md). In every public set but `native` and `dawn` half of the clips are played with noise blocking "strong".

## Sets

| Name | What it looks at | Clips |
|---|---|---|
| `native` | all instruments, one note at a time, at their own sample rate and level | 3,247 |
| `dawn` | the note sounds already when the app is opened; only notes that were never taught | 761 |
| `strings` | one string is plucked while others ring, 12 to 36 dB softer than the plucked one; in 144 more clips nothing else rings (not scored) | 720 + 144 |
| `fresh` | the same with a guitar and a ukulele that were never used to choose anything. 11 of their 16 recordings were among those that taught the scale | 320 + 64 |
| `seq` | one string after another, about equally loud | 180 |
| `slide` | the note moves without a pluck; `touch12`: a finger is laid on the middle of a ringing string, which leaves the octave | 54 |
| `legato` | winds and bows slur into the next note | 72 |
| `jump` | a string is tuned while it still rings and then plucked again | 168 |
| `glide` | a string is tuned quickly while it sounds | 168 |
| `over` | a soft high note over a loud low one that rings on | 240 |
| `tune` | tuning, holding still, beating. The true movement of the string is measured apart from any engine. Clips whose own recording does not hold still are left out | 710 |
| `vary`, `order`, `start1` | the owner's guitar and room; only on the owner's computer, left out elsewhere | |

## Reading the figures

- `right / wrong / blank`: % of the time in which the right note, another note or nothing stands there. Counted from 0.15 s after the beginning of the note (`native`, `vary`, `order`), from 0.4 s (`dawn`), from 0.25 s (`slide`, `legato`), from 0.3 to 1.7 s (`strings`, `fresh`, `seq`).
- `caught`: % of the notes that were shown rightly at least once.
- `held`: % of the clips in which a wrong note stood for 0.1 s or more. **The most important figure for phantoms**: a wrong note that stays is far worse than a flicker.
- `first / late`: time until the note is shown, median / 9 in 10.
- `other`: % of the time in which a string that only rings along is shown instead of the plucked one.
- `never`: % that were never answered.
- `turning / after / settled`: error in cents while the string is turned / later than half a second after it / % that are within 2 cents after half a second.
- `beats / beats90`: how far the shown pitch wanders on beating strings, in cents, median / worst tenth.
- `arrives`: time until the new pitch is reached within 6 cents.

A note is right within 60 cents of the frequency that really sounded (50 cents in `strings`, `fresh` and `seq`, where other strings are near); everything else is wrong, a semitone beside it as well as an octave. The label of a recording counts nothing. For 23 notes two answers count as right, because the sound alone does not settle which one is the pitch, as with bells (third column of `truth.txt`).

## Baseline (0.3.1) beside 0.3.0 and the old engine (0.1.1-dev18)

0.3.0 has the figures of 0.2.1 to the last digit.

| | dev18 | 0.3.0 | 0.3.1 |
|---|---|---|---|
| 3,247 notes: right / blank | 87.9 / 10.5 % | 97.2 / 1.4 % | 96.5 / 2.1 %, see below |
| of these C0 to B1: a wrong note for 0.1 s or more | **2.9 %** | 8.6 % | 8.6 % |
| of these C6 to C8: until it is shown | **71 ms** | 95 ms | 95 ms |
| while other strings ring: right | 65.4 % | 99.8 % | 99.8 % |
| error while turning | 2.5 cents | 1.1 cents | 1.1 cents |
| beats, worst tenth | 14.6 cents | 2.7 cents | 2.7 cents |
| 3,247 notes: a wrong note for 0.1 s or more | 5.1 % | 4.1 % | 4.1 % |
| the owner's guitar: right / wrong | 63.3 / 7.7 % | 88.9 / 0.26 % | 87.1 / 0.00 %, see below |

0.3.1 lets go of a dying or stopped note sooner, and `native` and `vary` count that as blank ("Take care"). In bold: the two things the old engine did better. Its other figures are in `baseline/mono-dev18.json`.

## Going down to single sounds

`python -m lab.mono clips <name> <set>` lists the 30 clips in which most goes wrong, with two names the clips that differ most between the two results. With the name of a clip added it prints the truth and what stood there, stretch by stretch. The results lie in `DATA/mono/out/<name>/<set>.txt`, a line for each clip: its name, then for every hop `samples heard:hertz`, 0 for nothing.

## Take care

- **One clip is not nothing, but not much.** In `native` one clip is 0.03 points, in C6 to C8 already 0.19. `check` marks every change above 2 % of the figure (or 0.05), so a single clip can make a line "worse". Look at the clips before you believe a mark, in either direction.

- **`native`, `vary` and `order` count the time after the player's own stop as sounding**, so an engine that lets go of a stopped note sooner looks worse there: 0.3.1-dev5 by 0.2, 2.0 and 1.5 points of blank, 0.3.1 by 0.7, 1.9 and 1.3, and hardly any of it was a note one could still hear well (tried.md). Judge by how loud the note still was.
- **No set measures how long a note stays after its end.** `lab.quick` looks at a few cut strings, some of them cut soon after their stroke; the scenes of 2026-12-30 lie on the owner's computer: long notes in `audio/lab/end/bench` (`run2.py`), short notes and damped chords in `audio/lab/short/bench` (`short/tools/run3.py`), 60 real accompaniments with the pickup as the truth (`short/tools/comp.py`). So do some 500 sounds against a wrong end (`end/tools/on.py`, `cases.py`, `standstill.py`; `short/tools/cases3.py` to `cases6.py`, `codex1.py`, `swell.py`, `rings.py`, `repeat.py`, `noisy.py`): brushed strings, vowels, slides, pedals, courses tuned to a standstill, hums that beat, a quiet string under louder ones. Use them before you touch `remains`, `stopped` or `creep`.
- **Do not judge by `native` alone.** Every engine hears single notes well. The differences show when other strings ring, while tuning and in a noisy room.
- **Look at the registers, not only at the total.** What goes wrong in the lowest octave disappears in the average.
- One note in four (812) was never used to teach the scale (`never taught`). If that figure falls behind the total, the scale has learned by heart.
- The truth was measured from the sound (`truth.txt`). 15 recordings lie more than 60 cents beside their label.
- Every clip of `native` begins in silence, so even a flute begins as sharply as a pluck there. What depends on how a note begins has to be judged by the other sets.
- Do not judge listening by a screen recording made on the same phone. While the screen is recorded, the app gets a weaker microphone signal.
- A note shown before the first pluck (`before` in `start1`) is the noise of the room taken for a note. In one room it was a dehumidifier, shown as C1.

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
| `new_sums`, `new_sessions`, `new_plays` | the first three with instruments that nothing was taught with or chosen by |
| `gsdev`, `gsseal` | real accompaniments on an acoustic guitar, 30 + 30 (GuitarSet) |
| `techseal` | real chords on electric guitars, 16 (Guitar-TECHS) |
| `ustrum` | six strums of the owner; only on the owner's computer |

`passages.py` holds the recipes; its docstring names all kinds and switches. A new recipe is one line. `t1` to `t8` and `t10` to `t12` are the passages to teach with; their instruments never occur in the test sets.

`python -m lab.poly clips <name> <set>` lists the clips in which most goes wrong; with the name of a clip added it prints its strokes and everything that is missed or false in it. The results lie in `DATA/poly/out/<name>/<set>.txt` (and `<name>.preset`), a line for each clip: its name, then for every hop `samples heard@centre of the look:hertz~sure/...`; `~` at the end of a tone: its pitch is not known; hertz below 0: so says the string with this target; `-`: nothing.

## Baseline (0.2.1)

missed / false (cost), first light in ms:

| | Chromatic | as a preset |
|---|---|---|
| sums | 11.5 / 2.1 (13.6) 170 | 1.7 / 3.4 (5.1) 134 |
| sessions | 9.6 / 2.8 (12.3) 113 | 5.2 / 4.3 (9.5) 81 |
| plays | 4.1 / 2.5 (6.6) 22 | |
| hands | 9.9 / 3.6 (13.5) 170 | 1.5 / 1.2 (2.7) 132 |
| bells | 23.8 / 2.3 (26.0) 253 | 6.0 / 3.4 (9.4) 147 |
| pegs | 6.0 / 2.6 (8.6) 117 | 14.4 / 4.9 (19.3) 117 |
| middle | 30.6 / 2.5 (33.1) 104 | 23.5 / 4.1 (27.6) 93 |
| new_sums | 17.1 / 2.1 (19.2) 194 | 2.5 / 2.1 (4.6) 144 |
| new_sessions | 13.8 / 3.8 (17.6) 120 | 2.3 / 3.2 (5.5) 105 |
| new_plays | 12.5 / 2.7 (15.3) 116 | |
| gsdev | 8.1 / 4.1 (12.2) 91 | |
| gsseal | 5.7 / 5.0 (10.7) 98 | |
| techseal | 3.2 / 1.9 (5.1) 121 | |
| ustrum | 7.2 / 1.7 (8.9) 182 | |

The two columns cannot be compared line by line: a preset is asked only about passages in which nothing but its own strings sounds. In `pegs` many strings are turned further than the 120 cents in which a preset looks for them.

## Take care

- **These sets are no longer sealed.** The forms, thresholds and weights in the app were chosen by looking at `gsdev` and at sets very much like `sums`, `sessions`, `hands` and `bells`; the others have been seen as well. Expect new sound to do a little worse. For the next larger change make new passages with new seeds and instruments, write down the marks beforehand, and open them once.
- **Fix the marks before you measure**, and decide with all sets, not with the one that improved.
- About a quarter of the false tones in the sums are really in the recordings: open strings that ring along, a tone of a piano's frame.
- `cost` moves by about half a point by chance (sets of 30 to 100 clips). `check` therefore reports only changes above 0.5; look closer at anything near it.
- Compare engines at equal misses. A single threshold makes one look better than it is.
- A test with only one kind of wrong question teaches the wrong thing: silent strings between sounding ones, empty places and real octaves all have to occur.

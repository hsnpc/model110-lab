# Tests for Mono

`python -m lab.mono check` plays all sets with the current app and compares them with `baseline/mono.json`. `play <name>` and `score <name> <name>` show several versions side by side. Everything is played in Chromatic, through the app's microphone path.

## Sets

| Name | What it looks at | Clips |
|---|---|---|
| `native` | all instruments, one note at a time, at their own sample rate and level | 3,247 |
| `dawn` | the note sounds already when the app is opened; only notes that were never taught | 761 |
| `strings` | one string is plucked while others ring, 12 to 36 dB softer than the plucked one; in 144 more clips nothing else rings (not scored) | 720 + 144 |
| `fresh` | the same with a guitar and a ukulele that nothing was ever chosen with | 320 + 64 |
| `seq` | one string after another, about equally loud | 180 |
| `slide` | the note moves without a pluck; `touch12`: a finger is laid on the middle of a ringing string, which leaves the octave | 54 |
| `legato` | winds and bows slur into the next note | 72 |
| `jump` | a string is tuned while it still rings and then plucked again | 168 |
| `glide` | a string is tuned quickly while it sounds | 168 |
| `over` | a soft high note over a loud low one that rings on | 240 |
| `tune` | tuning, holding still, beating. The true movement of the string is measured apart from any engine. Clips whose own recording does not hold still are left out | 710 |
| `vary`, `order`, `start1` | the owner's guitar and room; only on the owner's computer, left out elsewhere | |

## Reading the figures

- `right / wrong / blank`: % of the time in which the right note, another note or nothing stands there, from 0.15 s after the beginning of the note.
- `caught`: % of the notes that were shown rightly at least once.
- `held`: % of the clips in which a wrong note stood for 0.1 s or more. **The most important figure for phantoms**: a wrong note that stays is far worse than a flicker.
- `first / late`: time until the note is shown, median / 9 in 10.
- `other`: % of the time in which a string that only rings along is shown instead of the plucked one.
- `never`: % that were never answered.
- `turning / after / settled`: error in cents while the string is turned / later than half a second after it / % that are within 2 cents after half a second.
- `beats / beats90`: how far the shown pitch wanders on beating strings, in cents, median / worst tenth.
- `arrives`: time until the new pitch is reached within 6 cents.

A note is right within 60 cents of the frequency that really sounded. An octave off is wrong. For 23 notes two answers count as right, because the sound alone does not settle which one is the pitch, as with bells (third column of `truth.txt`).

## Baseline (0.2.1) beside the old engine (0.1.1-dev18)

| | dev18 | 0.2.1 |
|---|---|---|
| 3,247 notes: right / blank | 87.9 / 10.5 % | 97.3 / 1.4 % |
| of these C0 to B1: a wrong note for 0.1 s or more | **2.9 %** | 8.6 % |
| of these C6 to C8: until it is shown | **71 ms** | 95 ms |
| while other strings ring: right | 65.4 % | 99.8 % |
| error while turning | 2.5 cents | 1.1 cents |
| beats, worst tenth | 14.6 cents | 2.7 cents |
| the owner's guitar: right / wrong | 63.3 / 7.7 % | 88.9 / 0.26 % |

In bold: the two things the old engine did better. Its other figures are in `baseline/mono-dev18.json`.

## Take care

- **Do not judge by `native` alone.** Every engine hears single notes well. The differences show when other strings ring, while tuning and in a noisy room.
- **Look at the registers, not only at the total.** What goes wrong in the lowest octave disappears in the average.
- One note in four (812) was never used to teach the scale (`never taught`). If that figure falls behind the total, the scale has learned by heart.
- The truth was measured from the sound. The label of a recording and its real pitch can differ, and no instrument is assumed to be at A4 = 440 Hz.
- Do not judge listening by a screen recording made on the same phone. While the screen is recorded, the app gets a weaker microphone signal.
- A note shown before the first pluck (`before` in `start1`) is the noise of the room taken for a note. In the owner's room it was a dehumidifier, shown as C1.

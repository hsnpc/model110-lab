# What is still wrong

State: app 0.2.1. The heaviest first within each part. "Idea" means: not tried. Bring this list up to date whenever something is solved or found.

## Mono

| | Fault | Figures | What is known |
|---|---|---|---|
| M1 | **The lowest octave starts an octave or a twelfth too high**, for 0.1 to 0.3 s | `native`, C0 to B1: a wrong note for 0.1 s or more in 8.6 % (the old engine: 2.9) | Orchestral basses and cellos, above all bowed sections. Bass guitar, guitar and piano do not. In so short a look the harmonics of a low note are not apart yet. Teaching the scale again with more low notes did not help. Idea: let the answer wait until enough periods of the proposed note have been heard, for every pitch by the same rule |
| M2 | High notes appear a little late | `native`, C6 to C8: 95 ms (71) | The first look after a strike lasts 80 ms for every pitch (`least_` in the listener). **A remedy exists as a patch, see below** |
| M3 | A soft high note over a loud low one that rings on is never shown | `over`: 31 % never, shown 59 % of the time | Its lines lie on or near harmonics of the low note |
| M4 | A note that sounds already when the app is opened | `dawn`: 14 % blank | Without a past, a hum is as new as a note. Only sound that is nearly all tone is believed (`onlyTone`) |
| M5 | A finger laid on the 12th fret without a pluck is not noticed | `slide`, `touch12`: the new note is shown in 22 %, after 0.85 s | What is left are harmonics that were there before. Nothing new, so nothing begins |
| M6 | A quiet string goes blank while it still rings | the owner's guitar: blank 10.8 % of the time | Mostly after the tone has sunk into the noise of the room |

**The patch for M2**, [ideas/m2-short-first-look.diff](ideas/m2-short-first-look.diff), made on 2026-12-27, not in the app (`patch -p1` inside a copy of `cpp`, 14 lines more, 6 fewer). A look of 55 to 80 ms may answer already if it holds at least 40 periods of the note and is surer than usual (0.90 instead of 0.70). Such a look counts for itself, because looks of different length do not add up.

- Better: C6 to C8 first shown after 72 instead of 95 ms; `touch12` 33 instead of 22 % noticed; `jump` 3 ms sooner.
- Worse: 2 of 3,247 notes more with a wrong note for 0.1 s (a clarinet and a recorder), 1 of 168 in `glide`, the slowest tenth of `legato` 11 ms later. All other sets, the owner's among them, are the same.
- 0.90 was chosen after seeing the mistakes with 0.70 on these same notes, so expect a little less on new sound. `strings`, `fresh` and `seq` say nothing about it: they hold no note above 440 Hz.
- What to know if you go on: the scale was never taught with looks below 55 ms; `least_` is also the length that `wentOn` listens to; a strike is known only 40 ms after it began, and answers come in hops of 24 ms, so nothing smaller than a hop can be won.

## Poly in Chromatic

| | Fault | Figures | What is known |
|---|---|---|---|
| C1 | **Tones with hardly any harmonics are missed**: chimes, glasses, tines, bars | `bells`: missed 23.8 %. In an earlier test with chimes and glasses one alone was missed 9 % of the time, six or more together 60 % | One or two lines are little evidence. Teaching more bells to the second stage changed nothing, to the ear a little |
| C2 | **Soft tones in full chords are missed** | tones 12 to 30 dB below the loudest: 19 to 41 % missed (within 6 dB: 4 %) | By weight this is the main fault in ordinary playing |
| C3 | **Listening begins while strings ring** | `middle`: missed 30.6 % | Better than it was, the room is no longer learned from fading sound. Very steady held tones cannot be told from a hum |
| C4 | Two strings about 25 cents apart | false 20 per 100 at 17 to 33 cents | They are one line in a look of 0.34 s, and two tones closer than 40 cents are not allowed. The second string's harmonics then appear as octave and twelfth |
| C5 | One engine that runs on while the instrument changes every 16 s gets worse | cost 20.2 instead of 12.2 | Cause unknown. Changing to Mono and back cures it. Seven minutes of the same guitar stay at 12.4. Letting the number of remembered places fade did not help |
| C6 | The range | below 25 Hz the octave or twelfth is shown instead; above 2650 Hz most tones are dark | Above 2650 Hz only one harmonic lies below 5300 Hz, where the analysis ends |
| C7 | Machines that start later, and people talking, are shown as tones | a machine 20 dB below the loudest stroke: shown 56 % of the time | Rightly heard, not wanted. Counts as a phantom only while something is played |
| C8 | Vibrato is shown as two tones | 20 to 50 cents wide: false 18 per 100 | Two readings of one tone in one look |
| C9 | Short flashes | about 8 a minute in calm playing, 2 of them longer than half a second | Mostly a harmonic of a sounding tone shown as a tone of its own |
| C10 | A hum stays lit when the microphone begins with zeros | only if the stream starts with more than 0.1 s of zeros and the app opens in Poly | The room is then learned from silence. Cure, tried and working: in `front_end.cpp` do not count hops of pure zeros at the very beginning (`if (end_ == hop_ && hopPeak_ == 0.0) end_ = 0; else if ...`). Not in the app because it shifts the hops of Mono as well |

## Poly with a preset

| | Fault | Figures | What is known |
|---|---|---|---|
| P1 | **A steady machine tone within 20 cents of a string stays lit** if it was there when listening began | 94 % of the time, while other strings are played | The room is learned only while nothing is lit. Learning it also while something is lit helps only if the player waits 3 s before the first pluck |
| P2 | Held flute and trombone notes go dark after 2 to 3 s | lit about half of the time | Ear and second stage were taught with notes that decay. Other winds, organ and bows stay lit |
| P3 | A high string lights when a low one rings whose harmonic lies there | the main false light: `sums` 3.4, `sessions` 4.3 per 100 | |
| P4 | Listening begins while strings ring | `middle`: missed 23.5 % | Heard at the next stroke |
| P5 | Strings further than 120 cents off are not looked for | `pegs`: missed 14.4 % | 240 cents doubled the false lights |

## Both

- **One listener instead of two.** `Crowd` with the strings of a preset given as places known from the start (nothing taught for it) had cost 8.0 against 8.8 of `Chorus` on open passages, but 10.3 against 7.7 on instruments never used before. One engine looks possible; it has to be taught for it. It would also remove 119 lines that stand twice.
- **A full round of teaching is owed** for the Chromatic second stage (teach.md).
- **New sealed test passages** are needed before the next larger change. All present ones have been seen.
- Never measured: the slowest hop on a phone; a wired headset (3.5 mm) as input.

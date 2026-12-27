# Real guitar playing with measured truth

`gsdev`, `gsseal` and `techseal` are the only real playing among the public Poly tests. `lab/poly/strums` makes them; no engine of this project was run, read or tuned to for the truth. The sets are used for testing only, never for teaching.

| Set | What | Clips | Sound | Strokes |
|---|---|---|---|---|
| gsdev | accompaniments on an acoustic guitar, players 00 to 02 (bossa nova, funk, jazz, rock, singer-songwriter) | 30 | 848 s | 7,168, and 476 tones that nobody annotated |
| gsseal | the same, players 03 to 05 | 30 | 854 s | 5,886, and 710 |
| techseal | slow chords on electric guitars, players P1 and P2 | 16 | 528 s | 391, and 3 |

Sound: GuitarSet (Zenodo 3371780), one microphone in front of the guitar, the first 32 s of each recording. Guitar-TECHS (Zenodo 14963133), a microphone in the room, 32 s of each recording. One second of quiet goes before each clip, noise with the spectrum of the clip's own quietest moments.

## How the truth was measured: GuitarSet

1. **Pitch.** In the string's own channel the momentary frequency of up to 12 harmonics is measured from the phase (windows of 85 ms every 10 ms), and one law is fitted, f_k = hz k sqrt(1 + B k²). Lines count by how far they stand above the other five channels and the noise. The annotation only says where to look.
2. **When.** Beginning: the jump of the upper frequencies in the channel. End: when the lines fall by 22 dB within a quarter of a second, when the next stroke comes, or when they no longer stand clear. Where nothing is annotated the channel is read all the same; a steady tone well above all other channels becomes a row marked `found`.
3. **In the microphone.** For every look one complex factor per line is fitted so that all strings together make the microphone's spectrum. From this follow the level of each string in the microphone, how many of its lines stand clear (`seen`) and how many of those are its own (`own`).
4. The microphone hears a stroke 2 to 4.5 ms after the pickup. All truth is moved to the microphone's clock.
5. `may`: tones that may be there but cannot be vouched for (muted strokes, tails, lasting lines nothing explains). They excuse a listener that shows them and are not demanded.
6. `repair_found.py` takes out tones marked `found` whose own channel contradicts their pitch. `build.py` runs it after `pack.py`; without it the truth has 25 wrong tones in gsdev and 86 in gsseal.

For Guitar-TECHS there is no channel for each string. The MIDI of its pickup says which notes were fingered, and every pitch is then measured in the sound.

## How good it is

- Pitch against lines of the microphone that stand alone, later than 0.3 s after the stroke: the middle half lies within -0.8 to +1.2 cents, 98 % within 5 cents.
- 99.9 % of the listed tones have a line in the microphone (98.4 % in techseal).
- A flawless listener would be charged about 0.15 % missed and 0.1 to 0.55 false per 100.

## Known weaknesses

- **The body of the guitar** rings at about 105 and 195 Hz at every stroke, often louder than the strings. It is real sound but no note. A listener that shows it is counted as wrong; `body` in the npz file lets you count such tones apart.
- When a line of a string falls near these resonances it is pushed 6 to 15 cents away from its place. `hz` follows all harmonics together.
- Half of the strokes are stopped within 0.25 s, so only a quarter of the string time has to be heard by the rules.
- Open strings that ring along and are listed nowhere: 0.55 false per 100 in gsseal, 0.09 in gsdev.
- `seen` is on the careful side: it may demand one line too few, hardly ever one too many.

## Making them again

`python -m lab.poly.strums.build` runs everything: `prep.py` (sound at 12 kHz), `gs.py` and `techs.py` (truth, about 20 s a clip on one core), `pack.py`, `repair_found.py`, `verify.py`. The seeds are fixed: from the same input come the same files, byte for byte.

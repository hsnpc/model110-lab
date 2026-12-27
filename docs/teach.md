# Teaching the learned numbers

The app holds 32,567 learned numbers in five files. Nothing in them is written by hand.

| File in the app | What | Taught by |
|---|---|---|
| `mono/yardstick_weights.inc` | the scale of Mono | `lab.teach mono` |
| `poly/ear_weights.inc` | the ear for presets | `lab.teach preset ear` |
| `poly/chorus_weights.inc` | `later` and `trusted` for presets | `lab.teach preset later` |
| `poly/crowd_ear_weights.inc` | the ear for Chromatic | `lab.teach free ear` |
| `poly/crowd_weights.inc` | `later` and `trusted` for Chromatic | `lab.teach free later` |

All nets are small (two hidden layers) and are taught in plain numpy, no other library. A weights file is C++ and goes into the copy of the app that you test; `learn.read` reads it back.

## The scale of Mono

```
python -m lab.teach mono examples m1,m2,m3,m4,m5,m6      # seeds 101 to 106, 2 min each
python -m lab.teach mono learn m1,m2,m3,m4,m5,m6 out.inc # LEARN_TIME
python -m lab.teach mono judge out.inc m1                # figures on notes that were never taught
```

`feed.cc` lays recorded notes and made strings together into what a listener meets: alone, over others that ring, struck with others, with a hand, noise, hum, a small microphone, or nothing new at all. **The app's own code** then finds lines, proposes notes and describes them; so the scale is taught exactly what it will be asked. If `propose` or `describe` changes in the app, the scale has to be taught again.

One recorded note in four is held out. The scale in the app came from exactly these commands on 2026-12-25 (with the code of that day; `Yardstick` has changed a little since).

MONO_PROOF

## The nets of Poly

An ear taught on still chords knows nothing of what it will be asked while listening. So the engine itself plays the teaching passages and writes down what it asks (`hooks.py` puts a few lines into a copy of its sources), and the truth of the passages gives the answers.

```
python -m lab.poly sources teach                          # single notes to teach with
python -m lab.poly make t1 t2 t4 t5 t6 t7 t8 t10 t11 t12  # long: about an hour
python -m lab.teach play r1 free t1,t2,...                # round r1; or: preset
python -m lab.teach free ear   r1/t1,r1/t2,... ear.inc
python -m lab.teach free later r1/t1,r1/t2,... later.inc
python -m lab.teach judge free later later.inc r1/t11
```

Put the new files into a copy of the app, let **that** copy play the passages again (`--app`), teach again. Two or three rounds settle. `--from <file> --rate 0.001` goes on from existing weights instead of starting afresh.

POLY_PROOF

How the weights in the app came about:

- Chromatic: five rounds from t1 to t8 with growing code. The ear is that of the last of these rounds. `later` and `trusted` were then taught **further** (rate 0.001, 4 epochs) with t10, t11 and t12, which hold turned strings and listening that begins in the middle.
- Taught from scratch on the same material, `later` had a better log loss on every open set and fewer ghosts on turned strings, but on the owner's strums it held a harmonic of the high string for a tone of its own for 5 s. Taught further it did not. So: **the log loss does not decide, playing the test sets does.**
- Presets: two rounds, passages of the same kind made by an earlier program.
- Still owed: one full round with today's code over all teaching passages. The second stage has seen the newest code only on t10, t11 and t12.

## Learned on the way

- **Teach what will be played.** Long sessions, tones that belong to no string, the highest and lowest notes, bodies and picks and damped strokes were each a hole until they were in the teaching passages.
- Take a fact out of the engine and the places of the others move: change weights and facts together.
- Four epochs are enough for an ear; more spoils it. Differences in log loss below 0.003 are noise.
- Larger nets, more inputs of the same kind, the width and decay of lines brought nothing.
- Never teach with anything from the test sets, and never with `guitarset` or `guitartechs`: they are the only real playing there is to test with.

# Teaching the learned numbers

The app holds 61,524 learned numbers in three files (0.2.1: 32,567, 0.3.0: 45,095, 0.3.1-dev3: 72,935). Nothing in them is written by hand.

| File in the app | What | Taught by |
|---|---|---|
| `mono/yardstick_weights.inc` | the scale of Mono | `lab.teach mono` |
| `poly/reader_weights.inc` | the ear of Poly (up to 0.3.0 `poly/crowd_ear_weights.inc`, another kind of net) | `lab.teach ear` |
| `poly/crowd_weights.inc` | `later` and `trusted`, the second stage of Poly; the weights of its last fact, that a string is expected here | `lab.teach later`; `lab.teach strings` |

**From 0.3.1-dev4 on Chromatic and presets have the same nets.** Up to dev3 presets had nets of their own (`poly/ear_weights.inc`, `poly/chorus_weights.inc`). In the recipes below, up to 0.3.1-dev3, the commands had one word more: `free` for Chromatic (`lab.teach free ear ...`), `preset` for presets; to teach those engines take this repository as it was then.

All nets are small (two hidden layers; the ear has a form of its own, `lab/teach/reader.py`) and are taught in plain numpy, no other library. A weights file is C++ and goes into the copy of the app that you test; `learn.read` reads it back.

**Rows that were played before 0.3.1-dev2 are of no use any more**: the engine heard them behind a gain that moved; now it stands still. The ear was taught anew for 0.3.1-dev3. The second stage was tried too and did not become better; it is that of 0.3.1-dev1. The scale of Mono was taught from sound that never went through the gain.

## The scale of Mono

```
python -m lab.teach mono examples m1,m2,m3,m4,m5,m6      # seeds 101 to 106, 2 min each
python -m lab.teach mono learn m1,m2,m3,m4,m5,m6 out.inc # 1 to 2 min
python -m lab.teach mono judge out.inc m1                # figures on notes that were never taught
```

`feed.cc` lays recorded notes and made strings together into what a listener meets: alone, over others that ring, struck with others, with a hand, noise, hum, a small microphone, or nothing new at all. **The app's own code** then finds lines, proposes notes and describes them; so the scale is taught exactly what it will be asked. If `FrontEnd`, `Lines`, `propose` or `describe` changes, the scale has to be taught again, with `--app <your copy>`. The shortest look among the examples is 55 ms: of anything shorter the scale knows nothing.

One recorded note in four is held out. The scale in the app came from exactly these commands on 2026-12-25 (with the code of that day; `Yardstick` has changed a little since).

Checked on 2026-12-27: these commands with today's code gave a scale as good as the one in the app. On 127,072 examples of notes that were never taught, and of made strings:

| | in the app | taught again |
|---|---|---|
| right | 82.2 % | 82.2 % |
| surely wrong | 2.20 % | 2.19 % |
| first 0.1 s: right | 69.8 % | 69.8 % |
| below 65 Hz: right | 60.0 % | 60.0 % |
| nothing new, taken for a note | 12.0 % | 10.6 % |

Played through all test sets, the new scale was equal or a hair better on the public ones, but worse on the owner's guitar (`order`: right 89.2 instead of 90.4 %, wrong 0.77 instead of 0.03 %; one situation, B3 plucked while the low E rings, 82.4 instead of 87.7 % right). Two scales taught the same way differ that much. So teach several, play all sets, and never choose by these examples alone. The scale in the app stayed.

## The nets of Poly

An ear taught on still chords knows nothing of what it will be asked while listening. So the engine itself plays the teaching passages and writes down what it asks (`hooks.py` puts a few lines into a copy of its sources), and the truth of the passages gives the answers.

```
python -m lab.poly sources teach                          # single notes to teach with
python -m lab.poly make t1 t2 t3 t4 t5 t6 t7 t8 t10 t11 t12  # 15 to 20 min; there is no t9
python -m lab.poly make b1 b2 b3 r1 r2 v1                 # 8 min, since 0.3.1-dev3: bars and tines, recorded struck and plucked instruments, vibrato (k1, k2, knocks: not for an ear, see below)
python -m lab.teach play r1 free t1,t2,...                # round r1, in Chromatic
python -m lab.teach ear   r1/t1,r1/t2,... ear.inc
python -m lab.teach later r1/t1,r1/t2,... later.inc
python -m lab.teach judge later later.inc r1/t11
python -m lab.teach play s1 preset t1,t2,... --every 4000  # told the strings; of these rounds only the second stage learns, so hardly any question to the ear is kept
python -m lab.teach strings s1/t1,s1/t2,... crowd_weights.inc --from later.inc
```

Put the new files into a copy of the app, let **that** copy play the passages again (`--app`), teach again. Two or three rounds settle. `--from <file> --rate 0.001` goes on from existing weights instead of starting afresh.

Checked on 2026-12-27 with one set only (t11, 126 clips): the whole chain works, from playing to an engine that listens with the new numbers. The nets of the app have a log loss of 0.106 (ear) and 0.090 (`later`) on what the free listener asks there, 0.214 and 0.205 on what the preset listener asks. `later` taught further on t11 came to 0.085. Nets taught from scratch on that one set listen, but much worse (bells: missed 72 %): all ten sets are needed.

How the weights in the app came about:

- Chromatic: five rounds from t1 to t8 with growing code. The ear is that of the last of these rounds. `later` and `trusted` were then taught **further** (rate 0.001, 4 epochs) with t10, t11 and t12, which hold turned strings and listening that begins in the middle.
- Taught from scratch on the same material, `later` had a better log loss on every open set and fewer ghosts on turned strings, but on the owner's strums it held a harmonic of the high string for a tone of its own for 5 s. Taught further it did not. So: **the log loss does not decide, playing the test sets does.**
- Presets: two rounds, passages of the same kind made by an earlier program.
- **0.2.2-dev1** (2026-12-28): `later` is two nets in one (96-48): that of 0.2.1 and a new one (64-32), weighed 1 : 2. The new one was taught afresh on one full round over t1 to t8, t10 to t12, l1 and l2:

```
python -m lab.poly.sittings make l1 l2
python -m lab.teach play e free t1,t2,t3,t4,t5,t6,t7,t8,t10,t11,t12,l1,l2 --app <copy with the new memory of places>
python -m lab.teach free later e/t1,...,e/l2 new.inc --epochs 8 --hidden 64,32 --chords 3
python -m lab.teach join <crowd_weights.inc of 0.2.1> new.inc 1/3 crowd_weights.inc
```

  From the same rows these commands give the file in the app again but for the last digit of ten numbers in the last layer. The engine that played round e already had a second stage taught in the same way (a first round, played with the net of 0.2.1). The ear is still that of 0.2.1.
- **0.2.2-dev2** (2026-12-28): both stages taught afresh in two rounds, with nine more passages: `h1` to `h3` (the hand stops some strings), `i1` to `i3` (every string within 1.5 cents), `w1`, `w2` (strums of strings on each other's harmonics, now all of them, now a few). ALL below stands for t1 to t8, t10 to t12, l1, l2, h1 to h3, i1 to i3, w1, w2, NEW for a copy of the app with the code of dev2, whose nets so far were those of dev1 with rows of zeros for the new inputs.

```
python -m lab.poly make h1 h2 h3 i1 i2 i3 w1 w2                       # 15 min
python -m lab.teach play a free ALL --app NEW                         # 25 min
python -m lab.teach free ear a/t1,...  a1.inc --seed 1                # four seeds, 1 to 2 min each
python -m lab.teach pupil free ear a/t1,... a1.inc,a2.inc,a3.inc,a4.inc ear.inc
   ear.inc into the copy, play again (round b), then
python -m lab.teach free later b/t1,... b1.inc --hidden 64,32 --epochs 8 --chords 3 --stopped 3 --seed 1      # four seeds
python -m lab.teach pupil free later b/t1,... b1.inc,b2.inc,b3.inc,b4.inc,<crowd_weights.inc of 0.2.1> later.inc --chords 3 --stopped 3
   later.inc into the copy: this is the first round. The second one the same, its ear taught on the questions of both rounds
```

  (`w1` and `w2` joined in the second round. The work was done with scripts of its own that do these steps; the commands above were written afterwards and tried one by one, not as a whole.)

  Four nets that differ only in their beginning differ in what they say; their mean lowers the log loss by 5 %, a pupil of the mean by 2 to 3 % at the cost of one net. Between the rounds log loss fell by 4 % and the cost on the open sets by 0.4.
- **0.2.2-dev3** (2026-12-28): the same without the six inputs that dev2 had given the ear (tried.md). The ear learned from the questions of dev2 with these six left out: four nets, a pupil. The engine with it played ALL once more (round c, 9 min), and the second stage learned from that: four nets with the stopped passages weighed 6 times, four with 12 times, and one pupil of these eight and the net of 0.2.1 (shares 3 : 3 : 1).

```
python -m lab.teach free later c/t1,... c1.inc --hidden 64,32 --epochs 8 --chords 3 --stopped 6 --seed 1       # four seeds, then the same with --stopped 12
python -m lab.teach pupil free later c/t1,... c1.inc,...,c8.inc,<crowd_weights.inc of 0.2.1> later.inc --chords 3 --stopped 3
```

  To begin from nothing with the code of dev3, do the two rounds of dev2 with these weights.
- **0.3.0** (2026-12-29): the code of dev3, both nets taught again with five passages more: `a1` to `a3` (strings plucked one after another), `a4` and `a5` (one is stopped at the moment another is struck). ALL as above:

```
python -m lab.poly make a1 a2 a3 a4 a5                                     # 5 min
python -m lab.teach play d free ALL,a1,a2,a3,a4,a5                         # with the app as dev3 was; 25 min
python -m lab.teach free ear d/t1,... d1.inc --picked 2 --seed 1           # four seeds
python -m lab.teach pupil free ear d/t1,... d1.inc,d2.inc,d3.inc,d4.inc plain.inc --picked 2          # two seeds, the better one
   plain.inc into a copy, play again (round e), then
python -m lab.teach free later e/t1,... e1.inc --hidden 64,32 --epochs 8 --chords 3 --stopped 12 --seed 1     # three seeds, then three (e4 to e6) with --stopped 24 --picked 2
python -m lab.teach pupil free later e/t1,... e1.inc,e2.inc,e3.inc,e4.inc*0.67,e5.inc*0.67,e6.inc*0.67,<crowd_weights.inc of dev3>*2 plain2.inc --chords 3 --stopped 3     # three seeds, the best
python -m lab.teach shift plain.inc -0.25 ear.inc                          # the ear said yes a little too easily
python -m lab.teach shift plain2.inc 0.125 later.inc                       # and the second stage makes up for half of it
```

  Round e has to be played with the ear before it is moved. A second stage taught on a round that was played with the moved one held on to everything (tried.md).
- **0.3.1-dev1** (2026-12-29): the ear of Chromatic is a new one, `Reader` (engine.md), taught from nothing; the second stage hears one fact more and is taught as the score counts. Three trial rounds came first, while the form of the ear was still changing; then one over half of the passages, one over all of them, and one over the other half by the engine that had the final ear. The ear learned from the first two of these (2.4 million questions, three beginnings, one pupil; log loss on instruments never taught 0.131, 0.128, 0.131, the pupil 0.123), the second stage from all three (four beginnings, one pupil).

```
python -m lab.teach play f free ALL,a1,a2,a3,a4,a5 --app NEW               # 25 min; needs an engine that listens tolerably already: that of the app does
python -m lab.teach free ear f/t1,... r1.inc --epochs 6 --seed 1           # three seeds, 10 min each
python -m lab.teach pupil free ear f/t1,... r1.inc,r2.inc,r3.inc reader.inc --epochs 6
   reader.inc into the copy as reader_weights.inc, play again (round g), then
python -m lab.teach free later g/t1,... g1.inc --hidden 64,32 --epochs 8 --chords 3 --stopped 3 --unheard 0.3 --seed 1      # four seeds
python -m lab.teach pupil free later g/t1,... g1.inc,g2.inc,g3.inc,g4.inc crowd_weights.inc --chords 3 --stopped 3 --unheard 0.3
python -m lab.teach shift reader.inc -0.5 reader_weights.inc               # the ear said yes a little too easily; the second stage stays as it was taught
```

  (The work was done with scripts of its own that do these steps, on the owner's computer `../audio/lab/next/tools`: `playf.py`, `teach_final.py`, `z_later2.py`. The commands above were tried one by one on a small round, not as a whole.)

  `--unheard 0.3`: a true tone that the score does not ask for (too soft, or with every line on a harmonic of another) counts a third in the lesson, and a no counts for the time that can be seen. The score weighs mistakes in the same way.
- **0.3.1-dev3** (2026-12-30): only the ear of Chromatic, taught anew behind the gain that stands still, with passages of bars and tines (`b1` to `b3`), of recorded struck and plucked instruments (`r1`, `r2`) and of vibrato (`v1`), and with a lesson that had been repaired (tried.md: four mistakes in it). 2.4 million questions of two rounds: `n1` asked by 0.3.1-dev2, `n2` by an engine with a first ear taught on `n1`. ALL as above, NEW = b1,b2,b3,r1,r2,v1, KNOCKS = k1,k2. What was done, step by step:

```
python -m lab.teach play n1 free ALL,a1,a2,a3,a4,a5,NEW,KNOCKS --every 25                    # half an hour; the same with the next ear in a copy of the app: round n2
six teachers, each going on from the ears of 0.3.1-dev1 (r1.inc to r3.inc above) on n1 and n2, 6 to 7 epochs in all, 4 to 5 min for 3 epochs:
python -m lab.teach free ear n1/t1,...,n2/v1 e1.inc --from r1.inc --epochs 3 --rate 0.002 --seed 1           # four of them so
python -m lab.teach free ear n1/t1,...,n2/v1 e5.inc --from r2.inc --epochs 3 --rate 0.002 --mix root         # one with --mix root, one with --mix thin
the same six for two epochs more WITHOUT the knocks:
python -m lab.teach free ear <n1 and n2 without k1, k2> f1.inc --from e1.inc --epochs 2 --rate 0.0015        # and so on, each with its own --mix
python -m lab.teach pupil free ear <the same> f1.inc,...,f6.inc plain.inc --from <an earlier pupil> --epochs 3 --rate 0.002      # three beginnings; the one that refused fewest tines was kept
python -m lab.teach shift plain.inc -0.65 reader_weights.inc
```

  The knocks came in and out because of what they did (tried.md): whoever repeats this should leave them out from the beginning, which nobody has tried. (The work was done with scripts of its own, on the owner's computer `../audio/lab/anew/tools`: `playn.py`, `ear.py`, `goon.py`, `round_*.sh`; the nets lie in `../audio/lab/anew/nets`, `rE.p13` is the ear before it is moved.) `--from` for an ear, `--mix` and the commands above were tried one by one on small rounds.
- **0.3.1-dev4** (2026-12-30): presets have the nets of Chromatic. Taught were the 96 weights of one new fact of the second stage, that a string is expected here, on 870,000 moments of tones at strings (four clips of ten of all teaching passages but the knocks, played as presets by the engine as it is now); everything else stayed, so that Chromatic is the same to the last digit. Two numbers were measured, not taught: how much the ear's answers are raised where a string is expected and lowered out of reach of all (2.25, tried.md).

```
python -m lab.teach play s1 preset ALL,a1,a2,a3,a4,a5,NEW --every 4000 --app NEW                # 12 min
python -m lab.teach strings s1/t1,... crowd_weights.inc --from <that of 0.3.1-dev3>             # a no counts 1.65 times (--no), stopped strings 3 times: the defaults; seconds
```

  (Done with scripts of its own, `play1.py` and `later1.py` in `../audio/lab/one/tools` on the owner's computer; the commands above were tried on a small round.) A net of its own for presets, going on from that of Chromatic, had a log loss of 0.101 instead of 0.106 and was no better on the test sets. In this lesson a tone counts in full even if every line of it lies on a harmonic of another (`--unheard 1`): the score does not ask for such tones, but a player sees that the B string over a low E goes dark.
- Before that it was owed: one full round with today's code over all teaching passages. The second stage has seen the newest code only on t10, t11 and t12.

## Learned on the way

- **After teaching with passages of one kind, look whether the answers are still right on the mean.** Passages that hold far more of yes than ordinary playing make a net say yes too easily everywhere. `lab.teach judge ear <ear.inc> <round/set of other passages>` tells by how much all answers should be moved, `lab.teach shift` moves them.
- **Look at scenes, not only at sets, before the last choice.** The ear of 0.3.1-dev3 with knocks among its lessons was better by every set and had stopped hearing single tines of a kalimba.
- **Teach what will be played.** Long sessions, tones that belong to no string, the highest and lowest notes, bodies and picks and damped strokes were each a hole until they were in the teaching passages.
- Take a fact out of the engine and the places of the others move: change weights and facts together.
- Four epochs were enough for the ear up to 0.3.0; more spoiled it. The reader took six to eight, with one to two million questions. Differences in log loss below 0.003 are noise.
- Larger nets, more inputs of the same kind, the width and decay of lines brought nothing to an ear that is told of lines. What did: letting it read the sound itself around every harmonic, with one small net for all of them (tried.md).
- Never teach with anything from the test sets, and never with `guitarset` or `guitartechs`: they are the only real playing there is to test with.

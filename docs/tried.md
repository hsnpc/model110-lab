# What was tried, and what came of it

Look here before you begin. An idea on this list may still be right, but then say what is different this time.

## Lessons above all

- **Conditions do not add up to hearing.** The first engine had 116 slots, one for each semitone, several detectors and up to 2,270 conditions, each added because of some case. Its replacement decides in one place, with 107 conditions, and is better in nearly everything. What helped was asking "what is new in this sound?" and "how well does this note explain it?" instead of asking which detector to trust.
- **Slots of semitones are unfair.** In the old engine another A4 changed the frequency itself in 4 to 10 % of the hops.
- **One good figure on one set misleads.** Several versions won their own set and lost the rest.
- **Ask somebody else to look for holes.** Independent checkers found what the maker's own tests could not show: ghosts while a peg is turned, deafness after opening the app in ringing sound, a crash after a failed USB input.
- **Let a thing count by itself before you believe it.** Evidence that separates well when all neighbours are known can be useless when the engine has to find them.

## Mono

Kept:

- Only new sound counts. This ended the phantoms after another string had been plucked.
- A learned scale that sees everything relative to the note, asked by one place.
- Three opinions about the pitch, mixed, instead of switching between a slow and a fast filter.

Dropped:

| Tried | Result |
|---|---|
| teaching the scale again with better proposals for low notes and a wider range of made strings (from 20 Hz) | no better, the old weights stayed |
| letting slowly growing sound gather evidence as struck sound does | 8 of 761 notes gained, a little more noise shown |
| more doubt about the pitch at every new strike | tuning settles later |
| giving up on a strike early when weak rises prolong it | nothing gained |
| only the first 12 harmonics, or the scale itself, to tell a swelling note from a new one | more wrong notes on the owner's guitar |
| a sudden change of pitch thought possible at every strike, not only at a pluck | the needle is less steady |
| harmonics near the noise counting less | steadier by a hair, but the low E in the owner's room ended early in 8 of 72 |
| an allowed range around each string of a preset (180 cents) | a string further off showed nothing. The nearest string is shown now, however far |

## Poly: which kind of algorithm

Nine designs were worked out and criticised on paper, then the deciding questions were tested on sound.

| Idea | Result |
|---|---|
| keep the phase, predict the complex signal of every ringing tone and explain what is left | makes 1.6 to 1.8 times the errors of a simple counter. A ringing string can be predicted only to about -18 dB a third of a second after the pluck, and hardly at all on real recordings |
| rules that look for the cheapest explanation, without anything learned | tones that start together and strings nearly in tune at simple ratios cannot be settled by rules. A small net on the same evidence can |
| evidence from the phase beside the magnitudes | worth 1.13 to 1.20 times in a counter, 1.05 beside memory |
| **memory**: begin with what was heard a moment before, follow tones over time | **the largest gain of all**: 1.5 to 2.2 times fewer errors |

## Poly: details

| Tried | Result |
|---|---|
| telling the second stage what it believed or showed before | it makes itself believe: false tones 1.8 to 7.3 % |
| a look twice as long (0.68 s) beside the usual one | no better at equal moments |
| swapping one low tone for several at its harmonics, or the other way round | changed 2 looks in 1,000 |
| following every single line of a string; position between rivals, width and decay of lines as inputs | nothing |
| the evidence against the sound before the stroke | nothing |
| larger nets | nothing with short passages. With long ones a second stage of 64-32 cells brought as much as one more fact ("how busy is the playing") with 32-16 |
| memory of doubtful places | dropped. Only places where a tone was surely heard are kept |
| a remembered place that goes along with its string by one more rule | tunings a little better, strings wound up worse |
| a place only from tones that were really struck again | better in one class, worse in ordinary passages; the second stage was taught with the other kind. To be tried again with a full round of teaching |
| judging the room line by line | listening that begins in the middle gets better, a hum from the start brings 12 false per 100 |
| teaching a preset not to light for decoys (tones beside its strings) | decoys 9.2 to 2.0 %, but missed strings 1.9 to 3.6 % and cost 7.4 to 8.5 |
| learning the room also while something is lit | cures a machine tone only if the first pluck comes later than 3 s |
| a range of 240 cents around each string instead of 120 | twice the false lights; 65 instead of 120 gained nothing |
| shown above 2.2 instead of 2.5 | missed -0.6, false +0.4: a matter of taste. Together with a lower limit for going dark (2.25 and -0.5 instead of 2.5 and -0.25) a little better everywhere |
| teaching bells and bars alone | second stage: nothing; ear: a little better there, a little worse elsewhere |

## Poly: what is remembered in long sittings (2026-12-28)

Two designers who worked apart, asked what a listener may conclude from tones it has heard, came to the same form: a place is worth as much as it is probably still in use, and the number of places is the sum of that. It is in 0.2.2-dev1. Figures: long sittings of the open set p1 (released 11.1, a fresh engine 9.3).

| Tried | Result |
|---|---|
| no memory of places | 15.3; with a second stage taught without it still much worse. "Is this place known" is needed, "how many are known" hardly |
| places fade by half in 10 s instead of 40, counted as before | 9.8. 5, 7 and 10 s are alike. 40 s had never been measured; strings are struck again half as often after 6 to 10 s |
| **the same, and the count is the sum of what they are worth** | 9.4, with the rule for the room 9.1. No condition more, one threshold and one limit fewer |
| a tone heard where nobody knew one halves all other places | 8.9 to 9.4, but chords forget each other, false tones come back there. On top of the sum: nothing |
| forgetting by strokes instead of seconds | worse where strokes come fast |
| the count fixed, or only of the last 16 s | trades missed tones for false ones |
| what was known of the room stays known while it is still there | hum lines no longer come up in the middle of playing: false 6.4 to 1.9 in humming rooms, where the old count had hidden them (measured with places forgotten at every change) |
| the median or the mean of the looks as the room | the room is dropped again and again |
| the same rule, but "still there" judged by the look of 3 s ago as well | a pure tone that was once taken for the room stayed dark after a break of a second. The newest look alone decides |

And what was learned about teaching the second stage:

- Long passages in which instruments change (`l1`) and chords are followed by ringing strings (`l2`) cure the ringing out. Alone they make real strums worse: chords have to count three times.
- **The released second stage and a new one, weighed 1 : 2, are better than either**: the old one is good at real strums, the new one at sparse playing. As one net it costs no code (`lab.teach join`). Taught further from there, the gain on real strums is lost again.
- A second round, played by the improved engine itself, brought nothing more.
- The lower limits (2.25 and -0.5) are a trade: kalimba -2.8, piano better, real guitar +0.3 with 0.9 more false tones. If false tones are complained of, turn there first.
- The memory rule without the new second stage is no safe step: with a quiet guitar strummed every 12 s it cost 2.4 to 3.8 more and struck strings lit 50 ms later. Both together or not at all.
- A quick scorer that works on what the engine wrote down is a great help, but count a true tone once a moment: two tones within 40 cents were counted as two hits, and a net looked better than it was.
- The owner's six strums cost between 7 and 16 when the same sound begins some milliseconds later. Never judge by a single run of a short recording.
- A net was chosen on open sets and gained more on the sealed ones (3.9 for 3.1).

## Poly: a tone that is over, and an octave that never was (2026-12-28, 0.2.2-dev2 and dev3)

Three investigators worked apart from each other and from the one who built the remedy: how is a tone known to be over; what tells a true octave from a strong harmonic; do well tuned strings suffer. What they agreed on is in the engine.

**Where the phantoms came from** (0.2.2-dev1): about half of them on made passages, and most of them on real guitar, were tones that had **ended**. There the ear had mostly said no already, the second stage held on. Most of the others were octaves above a sounding tone whose even harmonics are 6 to 10 dB louder than the odd ones; there the ear said yes half of the time.

| Tried | Result |
|---|---|
| **the mean loudness of a tone's first eight harmonics beside its own best, as a fact for the second stage** | kept (9 lines). All facts of before read the strongest line; if a lower string has it too, it does not fall when the hand stops the upper one. Open strum, upper strings stopped: false 37.6 to 16 per 100 |
| **passages in which the hand stops some strings and others ring on** (`h1` to `h3`), weighed three times (in dev3 six and twelve times) | kept. Alone a quarter of the gain, together with the new fact false 8.6 instead of 37.6 (reckoned; played 14 to 18) |
| the course of the ear's answers: means over five stretches of time, steepest fall, seconds since the last yes, a bounded sum | next to nothing on top of the facts there are |
| each harmonic followed by itself, how many others fall at the same moment, the least fallen one | as good as the mean of eight, more code |
| no memory of the place, or only as it was before the tone began | fewer ended tones stay, but old ringing ones go dark |
| **how many cents the first five lines lie beside the harmonics of the other tones, foretold from those of their lines that nobody shares**, told to the ear; and a mean of it over a quarter of a second | was in dev2 (75 lines), taken out again: see below. For one string alone the best cue there is. It has to be measured against unshared lines: against a fit through all of them (`Ear::claim`) most of it is gone |
| the same averaged since the stroke | better for octaves, but blind to a string that was stopped. A quarter of a second serves both |
| rate of decay, beats, constancy of the surplus, unevenness of the lower string | no use, or the same news later |
| **the ear taught again on all passages** (it had last seen t1 to t8, played by older code) | the larger part of the gain. 96-48 cells instead of 64-32: a little better |
| **a pupil that learns the mean of four nets** | two thirds of what the four together gain, at the cost of one. Used for both stages |
| a second round, played by the engine with the new ear | 4 % less log loss, dev cost -0.4 |
| passages in tune (`i1` to `i3`, every string within 1.5 cents) and strums with and without the octave (`w1`, `w2`) | in the teaching since then. Without them the ear learns "exactly on a harmonic: no tone", and a well tuned instrument shows fewer strings |

**What the exact place is worth in playing.** An ear taught in the same way (four nets, a pupil) without these inputs, everything else the same:

| | without | with |
|---|---|---|
| standard sets, mean cost of 14 | 12.2 | 12.2 |
| upper strings stopped, `upper_dev`, `upper_test`: false | 23.2, 9.2 | 17.7, 5.4 |
| other instruments with stopped strings (`stopped`): cost | 10.3 | 10.3 |
| overtones of a sounding string that nobody struck, per 100 s of tones, 999 clips; guitars, ukulele, strumstick and bass alone, 286 clips | 1.03; 1.23 | 0.99; 1.08 (-0.14 [-0.49 +0.18]) |
| the owner's strums: cost, seconds of 658 Hz | 9.0, 4.4 | 8.2 (-0.8 +- 2.2), 4.4 |
| strings in tune on another's harmonic: shown | 73.9 % | 77.5 % |

So it helped where an upper string of a guitar was stopped, a little with strings exactly in tune, hardly with the octaves it was made for, and nowhere else. **Taken out again in 0.2.2-dev3.** With the second stage taught anew for the simpler ear, and the passages with stopped strings weighed 6 and 12 times instead of 3, the engine is as good as dev2 on the whole, not better: standard sets -0.3 against dev2 (-0.1 without the one clip of `ustrum`), 13 sealed kinds -0.25, long sittings +0.2, 37 special situations +0.3. **It is better on the electric guitar and worse on the classical one** (13 scenes made alike for both: -1.05 [-1.62 -0.47] and +1.45 [+0.83 +2.08]; `upper_dev` false 17.7 to 13.1, `upper_test` 5.4 to 7.5). Two things more got less: strings in tune on another's harmonic are shown 74.0 instead of 77.5 % of the time (dev1 67.8), one point below the mark that had been set; and overtones nobody struck came back a little, 0.99 to 1.13 per 100 s (+0.14 [-0.04 +0.33]; 0.2.1 0.93, dev1 1.15), with guitars, ukulele, strumstick and bass 1.08 to 1.36 (0.2.1 0.91).

What weighing did, by the quick scorer (stopped passages 3, 6, 12 times): `upper_dev` false 17.0, 14.9, 12.2, `upper_test` 8.5, 6.9, 5.9, cost of the other sets 13.37, 13.39, 13.50. **Before you write code for a fault, look whether the teaching simply holds too little of it.** But the quick scorer did not see what the weight cost: in playing the classical guitar became worse (muting +1.7 false [+0.3 +3.0]).

**A line of a hum that stands as a tone.** In 16 sittings in humming rooms (87 minutes) such lines stood for 107 s with 0.2.1, 58 s with dev1, 117 s with the new nets. They come up in accompaniments: the room is learned while nothing is shown and only from three seconds that were still, and a player who changes chords leaves no such pause. A line that is once shown then keeps the room from being learned at all.

| Tried | Result |
|---|---|
| **one second that was still will do as well** | kept, but only once something was played (7 lines). Standing lines 117 to 46 s, wrong tones in those rooms 2.46 to 1.71 per 100. In rooms made anew (`humps1`, `humpl1`) 2.13 to 1.84, missed 4.02 to 3.77. All other sets the same |
| the same from the very beginning | a tone that is held when listening begins is taken for the room: `heldmid` missed 8.1 to 10.8 |

**Strings that go dark for a moment.** In the owner's strums a ringing string blinks a little more often than in 0.2.2-dev1 (0.9 against 0.6 times a minute of its sound, mostly for less than 0.2 s). Hiding below -1.0 instead of -0.5 cures it (0.3) and lets stopped strings stand again: `upper_dev` false 17.7 to 24.8, `upper_test` 5.4 to 9.6. Left as it is.

- **Look which stage is wrong before you teach one.** The plan had been to teach the ear against stopped strings; the ear had been right all the time.
- Rows promise more than playing gives (stopped strings 8.6 and 14 to 18). Decide by playing.
- Log loss on the teaching passages hides a fault that is rare there. Look at passages made of nothing but the fault.

## Poly: strings plucked one after another (2026-12-29, 0.3.0)

The reviewer of 0.2.2-dev3 had found it: on a classical guitar whose open strings are plucked one after another and left to ring, the lowest string goes dark while it still sounds, and its octave stands in its place (C19). 82 Hz rings, then 247 and 329 Hz are struck: nearly all its lines lie on theirs. The first stage says no to 82 and yes to 165, the second one follows. So it was the ear's fault this time. The ear of 0.2.1 had seen no such playing either, but it doubted octaves more; since dev2 it had been taught that octaves are often really there.

| Tried | Result |
|---|---|
| **passages in which the strings are plucked one after another and all ring on** (`a1` to `a3`, kind `pick`), **and such in which one is stopped at the very moment another is struck** (`a4`, `a5`, kind `cross`), both stages taught again | kept. Not a line of code. Without `cross` the nets learn "it rings on" and hold what the hand has stopped |
| only the second stage taught again, the ear as it was | a fifth of the gain: cost of the classical passages 16.2 to 14, with both stages to 4.2 (quick scorer). What the first stage denies, the second one cannot know |
| **all answers of the new ear moved by -0.25** (one number) | kept. It said yes a little too easily, because the plucked passages count so much in its teaching and there nearly every question is answered by yes. On 13 other sets its log loss is lowest at -0.1 to -0.2 (the ear before: at 0). Moved, it misses as many tones as the ear before and says 10 % fewer false yes. `lab.teach judge free ear` prints by how much the answers should be moved |
| stopped strings weighed 2 or 4 times in the teaching of the first stage as well | nothing at all: it hears one look and cannot know that a string was stopped before |
| one ear that learns from six (the old one twice and four new ones) instead of four | no better than from four (log loss 0.1540 to 0.1547, 0.1532), though the six together are (0.1504). A net of 96-48 holds no more |
| the second stage taught anew on what the engine asks with the moved ear | out. Reckoned as good as the others (stopped strings +1.6), played much worse (+7.5 on `upper_dev`, 43 % of the muted strings lit for more than a second instead of 35): it holds on to everything, plucked and muted strings alike. An engine that lets go early writes down few moments in which a stopped string is still lit, and what is not in the rows is not taught |
| **by how much the second stage takes the ear's answers for higher than they are** (0, 0.125, 0.25: one row of biases) | 0.125. A dial between two wishes: at 0 strings stopped by the hand go out soonest and soft tones in chords are missed more often (standard sets +0.80), at 0.25 the other way round (+0.29, both guitars about 0.7 worse in the 13 scenes) |
| asking again about every candidate as soon as a tone more is accepted, not only about those that still have a chance (proposed by another AI, one condition less) | no help: classical 10.1 to 10.3, electric 3.0 to 3.6 |

What came of it, 0.3.0 against dev3 (no line of code more):

| | dev3 | 0.3.0 |
|---|---|---|
| classical guitar, sealed clips: everything; open strings one after another | 8.5; 7.2 | **6.3; 4.1**, proven |
| electric guitar, sealed clips | 4.9 | 5.3, not proven |
| standard sets, mean cost of 14 | 11.9 | 12.4 (+0.5; +0.3 without the one clip of `ustrum`); only `new_sums` proven, +1.3 [+0.3 +2.3] |
| long sittings, mean of 8 | 7.2 | 7.3 |
| the owner's strums | 7.8 | 9.2 (+1.4 +- 1.9) |
| strings in tune on another's harmonic: shown | 74.0 % | 70.9 % |
| overtones nobody struck, per 100 s: all; guitars, ukulele, strumstick, bass | 1.13; 1.36 | **0.95; 1.00**, proven |
| a hum that stands as a tone, 87 min | 34 s | 30 s |

- **Four engines later all of them lay on one curve:** plucked strings and soft tones on the one side, muted strings on the other. When every new net only moves along the curve, stop teaching: what is missing is news for the ear, not lessons.
- The quick scorer foretold the order of the second stages on the standard sets (reckoned 0.00, +0.01, +0.64; played +0.16, +0.29, +0.80), but not what they do with stopped strings (`upper_dev` reckoned +1.6, +2.5, +0.9; played +7.5, +3.1, -0.2).

## The app and its surroundings

- A screen recording on the same phone weakens what the microphone hears. Two "misses" reported that way were none.
- The microphone gives different sizes of blocks on different phones. The gain in front of the engine depends on them a little, so results move by fractions of a point.
- Android may choose a plugged-in device even if the built-in microphone is asked for by its type. The app therefore asks for it by its id.

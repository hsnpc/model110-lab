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

## Poly: an ear that reads the sound itself (2026-12-29, 0.3.1-dev1)

Where 0.3.0 still went wrong was asked first. A perfect first stage would bring the cost of the standard sets from 13 to 2 (reckoned; the second stage as it is): the ear was the narrow place. What it missed again and again were soft tones whose lines lie on harmonics of louder ones. It was told of **lines**: what was not picked as a line did not exist for it, and the limit for a line is made from the music itself. Four more inputs, better weights and larger nets had each brought next to nothing (above). So it got another kind of news.

Figures below: log loss of the ear on test sets with instruments that were never taught, same rows and same teaching within a row (two nets differ by about 0.002).

| Tried | Result |
|---|---|
| **the sound itself around each of 16 harmonics** (usual look, one of 0.68 s, the last 0.15 s, what was there before the last strike, whose harmonic the place is as well), read by one small net, the same for all | 0.180 (the 128 inputs of before) to **0.132**. Kept |
| **what stands half and a third of the way to the harmonics beside it**, whoever it belongs to | 0.155 to 0.141, in ringing sound too. Kept. Quarters and fifths as well: nothing |
| **three times as many questions, three beginnings, one net that learns from their mean** | 0.143 to **0.123**. Kept. It costs nothing but time to teach |
| the 128 inputs with a larger net (75,000 numbers) | 0.140, with 29,500 numbers the shared reader 0.132 |
| the written part of the odds | three tenths, right until now, harms this ear (0.132 to 0.137). One tenth |
| how every line began: looks of 32 ms around the stroke | nothing |
| a look of 1.36 s beside or instead of that of 0.68 s | -1 %; better for bells, worse for stopped strings. Out |
| **voices**: how loud each harmonic of a tone was when nobody else had a share in it, remembered as long as it is followed (150 lines) | the error of what is expected of the others falls from 10.9 to 4.7 dB where a voice is known; for the ear -2 %; switched off in the played engine nothing became worse that could be proven but `upper_dev` (+3.9 [+1.1 +7.3]). Out |
| the physical evidence reckoned with voices | nothing for the ear |
| the ear's last layer told to the second stage | nothing on instruments never taught |
| **the second stage taught as the score counts**: a true tone that need not be heard counts a third (`--unheard`) | cost -0.25 by the quick scorer. Kept |
| **what the evidence says, smoothed, as a fact for the second stage** | cost -0.17 for 3 lines. Kept. How rich the tone is and how rich the others are: -0.07 more for 20 lines, the part of its lines that others do not explain: nothing. Out |
| **all answers of the new ear moved by -0.5** (one number) | kept. It said yes a little too easily: its log loss is lowest at -0.3 on the mean of the open sets, at -0.5 on real guitar (`gsdev`), at -1.0 where open strings of a classical guitar ring together. Not moved: false 3.1 per 100 (moved 2.2, 0.3.0 2.6), and the octave above the lowest string stood for 33 of 389 s (moved 20, 0.3.0 6) |
| **showing tones from log odds of 1.5 on** instead of 2.25 | kept, together with the moved ear. With the ear as it was, two reviewers found alike that the lower limit only trades missed tones for false ones, mostly short flashes (12.5 a minute instead of 7.5), and the screen keeps every tone for up to 0.3 s. With the moved ear, all standard sets played: 2.25 missed 9.5, false 1.6 (0.3.0: 9.9, 2.6); 1.5 missed 8.0, false 2.2. With the hold counted both are alike; at 1.5 both kinds of mistakes are fewer than before |
| plucked passages (`a1` to `a5`) weighed 3 or 8 times in teaching the ear further, or the second stage | no help for that octave, the rest a little worse |
| the room taken off the looks before the ear reads them (a reviewer took the raw looks for the reason why hums were shown more often) | without new teaching much worse: lines of a hum stood for 55 s instead of 20 in 87 minutes. The net has learned to hear past the room. Out |
| for the second stage: how believable the lower tone was *at its best* that has this one as a harmonic | cost -0.10 by the quick scorer. Out: too little |
| **asking twice**: every tone judged once more, by another net, beside what the second stage itself says of the others in the same hop (the expert on time) | -0.15 (pupils 10.60 and 10.45; the expert had -0.25 on 0.3.0's ear). 15 lines and 4,000 numbers. Not now |
| what the ear had said of a tone just before the last strike | the sharpest cue there is for the false octave: a true tone was either not followed then (-7) or believed (+5), the false one was followed and doubted (-2 to 0). And yet only -0.16 (single nets), the octave a little shorter. Not now |
| a diary of places: what the ear said here in earlier strokes, doubts included, how long it lasted, how loud it usually is (the expert on time; 9 facts, 30 lines) | by the expert's reckoning on 0.3.0's rows -0.21 [-0.36 -0.07] on the mean of 18 sets, -0.50 on real recordings: half of the false tones there stand at two resonances of the guitar's body. Not tried in an engine |
| tones that all looks believe in belong to the company even if this look says no | cost +1.2. Out |
| the quiet fifth instead of the middle value as the noise beside dense chords | without new teaching: made passages better (-1.2, -1.3), real guitars worse (+0.7, +1.0). Out |
| level, news and weight of a tone fade only in the usual look, not in both while a stroke is young (a reviewer; nets as they were) | a trade: strings stopped by the hand -1.0 [-1.9 -0.3], `new_sums` +0.7, `bells` +0.3, together 0.0. Try it when both nets are taught anew |
| the least believable accepted tone is dropped first, not the first one in the list (a reviewer) | the same in 193 of 203 clips, cost 0.0 |
| **listening begins with the first whole look (0.34 s)**, not after 0.68 s; in the first second the room goes on being learned while something is shown | `middle` 29 to 21, the larger part of it by this |

What came of it, 0.3.1-dev1 against 0.3.0 (crowd, ear and reader together 93 lines more; learned numbers 45,095 to 72,935):

| | 0.3.0 | 0.3.1-dev1 |
|---|---|---|
| standard sets, mean of 14: missed, false, cost | 9.9, 2.6, 12.4 | **8.0, 2.2, 10.2** (-2.2); proven better 7 sets, proven worse none |
| real guitar, cost: gsdev, gsseal, techseal | 11.6, 10.0, 5.5 | **7.7, 7.5, 4.1**: -3.9 [-5.0 -2.9], -2.5 [-4.7 -0.9], -1.4 [-2.3 -0.7] |
| thirteen scenes, electric guitar | | **-2.3 [-3.0 -1.7]**, better in 12 |
| thirteen scenes, classical guitar | | **-1.4 [-2.0 -0.7]**, better in 10 |
| muted strings lit for more than a second: electric, classical | 17, 11 % | **9, 7 %** |
| the owner's strums, twelve slightly shifted runs | 9.2 | **1.6** (-7.6 +- 1.3) |
| strings exactly in tune on another's harmonic: missed, or shown though left out | 30.7 | **23.2** |
| 37 special situations, mean | | -0.6; better by more than 0.5 in 18, worse in 12 |
| humming rooms, 87 min: missed; wrong; standing lines | 4.9; 1.7; 30 s | 4.3; 1.5; 27 s |
| long sittings, runs: mean of eight | 7.3 | **5.7**, each of the eight better: p1 7.3 to 5.9, changing every 16 s 8.8 to 7.0, ps1 7.3 to 6.6, tu1 4.7 to 3.8, pl1 5.7 to 4.9, gsdev 10.4 to 6.9, gsseal 9.3 to 6.5, techseal 4.8 to 4.1 |
| **sealed**: 36 real accompaniments nobody had used | 9.6 | **7.1** (-2.5 [-3.4 -1.8]) |
| **sealed**: scenes of the classical, the electric guitar, 70 clips each | 6.6, 6.5 | **5.4** (-1.2 [-2.2 -0.3]), **3.8** (-2.7 [-3.8 -1.7]) |
| **sealed**: made passages with other instruments, mean of eight sets; long sittings, mean of five | | only **-0.5** (all clips -0.6 [-1.4 +0.1]; -0.7 had been asked); -0.55 |

So the gain is one for guitars, proven on sound nobody had seen. For other instruments it is much smaller than the open sets promised (-0.5 for -2.2): part of that was choosing by them. More instruments to teach with would bring more than more passages.

Worse:

- **Vibrato is shown as two tones** (`vib`, 16 clips of wind and bowed instruments): false 11.6 to 26.6. One may guess that the look of 0.68 s parts a vibrato of 5 to 6 Hz into lines; nobody has tested it.
- **The octave above the lowest string of a classical guitar** stands for 20 of 389 s (6), mostly beside the string and not instead of it. The string itself is dark less often (12 of 96 rounds, 16), the cost of these passages the same (3.4, 3.7).
- Several strings on one note (`same8`): false 0 to 2.9. Swelling notes +2.9, very high notes +2.6, eight octaves +4.1, one string struck again and again +2.1 (missed 0 to 2.0 %).
- A hop takes 1.2 to 1.7 times as long (engine.md).

- **When every further net lies on the same curve, the inputs are the fault.** 0.3.0 had ended with that sentence; it was right.
- **Ask what a perfect stage would bring before you work on it.** The truth put in the place of the ear, and of the second stage, takes an hour and says where the next week belongs.
- With this ear more rows and several nets still pay (0.143 to 0.123); with the old one they had stopped paying at a third as many.
- **Averages hide what comes back.** The first engine with this ear was better by 2.6 on the mean, and a reviewer who reckoned everything again found the old fault of the lowest string on a classical guitar in it, and a bass that seemed to sound an octave lower when tuned. The second was no fault: that one recording holds lines at half the pitch, 26 dB down. Look before you mend.
- Three small facts for the second stage each bring 0.1 to 0.16 by the quick scorer. Together they might bring 0.3 to 0.5; each alone is not worth its lines.

## The gain in front of the engine stands still (2026-12-29, 0.3.1-dev2)

The app multiplied the microphone's sound by 15.5 and gave way as soon as a block would have clipped, that is from raw peaks of -26 dB on: ordinary playing close to the phone. It came back by 8.5 % a block, 133 dB a second. In the test sets it stood below its place for 10 to 45 % of the time and came back two to seven times a second, and each time all bands rose together: the very sign of a stroke. Now the sound is multiplied and nothing else. Rises that no stroke explains, seven Poly sets: 26.0 a minute, now 18.2; real strokes found 81.0 %, now 82.9.

**What the lab had never seen.** It plays `native`, `dawn`, `strings`, `fresh` and `tune` as they were recorded, past the gain. In the app nothing goes past it. The same clips through the microphone path at an ordinary loudness (raw peak -15 dB, `gain/tools/monomic.py`):

| | | dev1 in the app | dev2 in the app | the lab until now, past the gain |
|---|---|---|---|---|
| `strings` | **a string that only rings is shown instead of the plucked one** | **2.90 %** of the time | **0.21** | 0.21 |
| | right | 96.9 % | 99.8 | 99.8 |
| `tune` | within 2 cents half a second after the turn | 94.7 % | 97.3 | 97.3 |
| | error while turning; wander of the worst tenth on beats | 1.06; 2.50 cents | 1.13; 2.73 | 1.12; 2.73 |
| `native` | right; a wrong note for 0.1 s or more | 97.3; 3.85 % | 97.5; 4.13 | 97.2; 4.13 |
| `dawn` | right | 87.6 % | 87.0 | 85.5 |
| `fresh` | right | 100.0 % | 99.9 | 99.9 |

**Two things had leaned on the old gain.** Mono on its false strokes: each was a chance to ask again what sounds, and without them slurs were noticed late. And all three listeners on its pressing down a loud knock by up to 24 dB: a finger on the phone's glass or a bang on the desk now killed the ringing note far more often. Both had to be mended where they belong.

| Tried | Result |
|---|---|
| **a weak rise that only says the shown note again is no new beginning** (`answer`), **and one that waits for its answer no longer keeps `creep` from working** | kept, two conditions changed, no line more. Before, the note's own evidence began anew at every weak rise, with nothing new to go by: its belief sank from 5 to -1 while it rang, and the way for slurs stayed shut for 0.7 s. With the still gain alone `slide` 97.9, `legato` 97.0 % right; with this 99.6 and 98.3 (moving gain 98.9 and 97.9) |
| **only the first twelve harmonics of the shown note can pose as a new one** | kept. `over` right 56.7 to 59.3, never 36.3 to 34.2 %, nothing else changed, the owner's guitar neither. Tried before and dropped because it had brought wrong notes on that very guitar: those came from the false strokes |
| **Mono: a knock excuses silence** while it lies in the look, but no longer than 0.7 s after the note was last heard in a look without any stroke; **and what is left of the note is compared with the noise of the very same look** | kept, 12 lines. String shown in the 1.4 s after a knock: 53.5 % with the still gain alone, 70.1 with this, 67.5 with the moving gain (180 scenes of `gain/tools/bang.py`, knocks 20 and 8 dB below and 3 dB above full scale; the last, clipped ones are worse than with the moving gain, 63 for 71). The second half also ended small blanks on the owner's guitar (`vary` 11.9 to 10.9 %, as with the moving gain) |
| the same with the 0.7 s counted from the last knock | **out, and the most instructive mistake of this step.** All three reviewers found it: every tick of a metronome of 80 a minute or more began the 0.7 s anew, and a string stopped by the hand stayed on the screen for good (with ticks 0.35 to 1 s apart for 2.9 s, as long as the test went on, in two of three scenes; 1.1 s as kept, 1.0 with the moving gain; `gain/tools/ticks.py`). A limit of eight times the usual patience did not help: a tick is in the look of 0.68 s but no longer in the noise of 0.34 s it was compared with, so every tick looked like the string |
| the same for every note that is older than the knock, not only for one that was heard without any stroke | out. Knocks have tones of their own. Taps three times a second while a string rings: another note 18.6 to 26.9 % of the time, with the rule as kept 20.5, and one condition fewer |
| **a look in which a knock hides every place of a tone that was seen until then tells nothing of it** (both Poly listeners, for half a second after a strike) | kept, 11 lines. Strings shown in the 1.4 s after a knock: Chromatic 83.0 % with the still gain alone, 88.2 with this, 89.3 with the moving gain; presets 85.2, 88.6 and 88.6. Hidden means: everything 12 dB below the tone's strongest line is covered. With 24 dB presets gained two points more under knocks, but **where chords change** (`plays`, `new_plays`) 0.7 and 1.0 false tones more per 100 stood: a new chord hides the old one just as a knock does. Without the half second tones that had ended stayed as long as anything hid them: cost +0.3 on the standard sets |
| the first look at a slur counts by its loudness like every other, not as 1.0; in both Poly listeners a tone without a line is 95 dB below its own best, not at -110 dB | kept: no figure moves, and loud and soft sound are now heard alike |
| **of an external device's two channels always both**, added and times 0.71, not the one that is much louder or else the mean | kept, code gone. Real stereo recordings with 6 dB between the channels had changed 130 to 1,200 times a minute, every change a click and mostly a stroke; one of twelve guitar notes went wrong for good. One channel alone now loses 3 dB, with the plain mean it would have lost 6 |
| the greatest strength of a harmonic forgotten by 40 dB a second instead of 20 (pitch meter), because the attack is no longer pressed down | tempting: `tune` error while turning 1.12 to 1.07, worst beats 2.73 to 2.45 cents. **Out**: slow beats, 0.5 to 2 a second, wander 2 to 5 cents more (Codex found it by reckoning, `gain/tools/beat.py` confirmed it), and that is what the owner's third rule forbids. The set `tune` has hardly any slow beats |
| a pluck that has left the shown note untouched has brought something else, as one out of silence has | `over` right 59.3 to 62.1, but a knock on the body brings a wrong note in 5.8 % instead of 3.2. Out |
| the harmonics of a note that rings on may grow by 3.5 dB more before they are news | `over` +0.5 (not proven), `seq` -0.6. Out |
| what counts as nothing in `Strikes`: 50 or 60 dB below the loudest of 2.4 s instead of 40 | real strokes 82.9 to 82.3 and 82.0 %, rises for nothing 18.2 to 19.3 and 20.0 a minute. A soft string right after a knock is heard all the same. Out |
| whether a note is still there asked where the pitch meter has its harmonics, not by the stiffness of the last look | the owner's guitar: `vary` +1.4, `order` -1.1. Out |
| the sound as it comes, the gate lowered by 23.8 dB instead | the last digits change everywhere, and constants would have to differ between microphone and device. Out |

What came of it, 0.3.1-dev2 against 0.3.1-dev1 (65 lines more, 187 fewer, nothing taught anew):

| | 0.3.1-dev1 | 0.3.1-dev2 | |
|---|---|---|---|
| Mono, a ringing string shown instead of the plucked one, at an ordinary loudness | 2.9 % | **0.2 %** | |
| Mono, three slightly different runs: `legato`, `slide`, `seq` right | 97.9, 99.8, 99.3 % | 98.3, 99.8, 99.95 | not proven |
| `over` right, never shown | 59.7, 30.7 % | 59.2, 34.2 | not proven; over held low brass never 35.8 to 52.5, proven; over low bowed notes right 58.5 to 64.3, proven |
| `glide` never arrives | 15.9 % | 17.9 | not proven |
| `jump` ends beside the pitch, never answered | 0.2, 1.4 % | **1.8, 3.2, worse** | proven: notes of a tenth of a second (M7) |
| The owner's guitar: `vary`, `order` right | 90.7, 93.2 % | **91.6**, 93.5 | the first proven; no wrong note left in either (0.9 and 0.0 % before) |
| Chromatic, 14 standard sets | | -0.25 on the mean | proven better: `sums` -1.1 [-2.0 -0.2], `new_sessions` -1.5 [-3.5 -0.1]; none proven worse |
| Strings stopped by the hand, seven sets | | -0.50 | `upper_dev` -3.0 [-6.5 -0.5], `upper_test` -0.7 [-1.4 -0.1] |
| Chromatic by instrument, missed: mbira, hand chimes | 45.2, 21.1 % | **54.1, 30.8, worse** | proven (C26) |
| water glasses, missed; dan tranh, false; piano, electric guitar, cost | 31.4; 12.2 %; 13.7, 5.1 | 15.8; 7.8; 12.7, 4.5 | proven here, but see the glasses below |
| Classical guitar, open strings: the octave of the lowest one stands, of 389 s | 20.2 s | **12.4 s** | |
| 13 scenes of an electric and a classical guitar | | -0.59 [-1.09 -0.11], +0.10 [-0.28 +0.45] | |
| Presets, eight sets | 10.45 | -0.03 on the mean, all clips +0.05 [-0.32 +0.41] | water glasses false 4.3 to 13.0 (8 clips) |
| The owner's strums, twelve shifted runs; 658 Hz stands | 1.6; 0.1 of 48 s | 2.2 (+0.6 +- 0.5); 0.0 | 0.3.0: 9.2; 4.9 |
| Long sittings, eight | | +0.07 on the mean | |
| 37 special situations | | -0.07 on the mean | |
| 87 minutes in humming rooms: lines of a hum that stand; wrong, missed | 27 s; 1.48, 4.33 per 100 | 33 s; 1.54, 4.11 | |
| Overtones of a sounding string shown as tones nobody struck, per 100 s of tones, 311 clips; guitars, ukulele, bass alone | 0.56; 1.12 | **0.35; 0.47** | proven: -0.21 [-0.40 -0.04], -0.65 [-1.41 -0.03] |
| Five steel-string guitars recorded by phone, the lowest string while others ring: shown | 62.9 % | 63.6 | |
| Strings tuned to each other's overtones, missed or shown though left out | 23.2 % | 23.0 | |
| **Chromatic 12 dB louder** (clipped at full scale like a microphone), four sets, 156 clips | 8.4 / 2.0 (10.3) | **6.3 / 1.9 (8.2)** | proven: -2.5 [-3.8 -1.3] over all clips; beside its own figures at the loudness of the sets +1.6 before, +0.3 now |
| 12 dB softer, the same clips | 7.8 | 8.0 | not proven |
| **Sounds not used for choosing in this step** (`next/sealed` on the owner's computer): 36 real accompaniments | 7.1 | 7.0 | -0.1 [-0.7 +0.6] |
| made passages with other instruments, eight sets | 11.4 | 11.8 | **+0.4 [-0.1 +0.9]**; worse `q9sums` +1.7 [+0.4 +3.4] and `q9pegs` +1.0 [+0.3 +1.8], better `q9pick` -1.3 [-2.3 -0.5] |
| the same by instrument, missed: mbira, hand chimes | 35.7, 16.1 % | **44.1, 24.2, worse** | proven again: +8.7 [+3.4 +14.8], +8.0 [+0.7 +17.4]. Bass guitar -3.0 [-6.0 -0.4]; the others within what chance does; the glasses' gain did not come again |
| the same 12 dB louder, 179 clips: beside its own figures | +2.1 [+1.1 +3.2] | -0.1 [-0.7 +0.4] | dev2 against dev1 at this loudness -1.0 [-2.3 +0.2] |
| The same sound 12 dB softer, 12 dB louder, in other portions: moments that stay the same | 24 to 97 % | 95 to 100 | |

Of the marks written beforehand two were missed: -0.3 was asked of the standard sets, and lines of a hum may stand a tenth longer at the most. `jump` was not to become worse.

**What it says.** The case for this change rests on Mono, on loudness no longer mattering and on less code. **Chromatic has won nothing on the whole at an ordinary loudness**: the -0.25 of the open sets is not there on sounds nobody had chosen by. The still gain itself does it (alone: `q9sums` +1.7, `q9pegs` +0.6); the rule against knocks adds 0.4 to `q9pegs` and to `q9plays`. The nets had learned from sound whose hard attacks were pressed down, and thin tones behind a hard attack, mbira and chimes, are what they fail on now. **Teach them anew before this is released.**

One more thought, not tried: the knocks, short percussive notes in Mono (M7) and thin tones behind a hard attack have one cause. In a look a short loud part outweighs all the rest, and the old gain, for all its harm, pressed it down. A limiter inside the look, never in front of `Strikes`, could take the place of all three rules against knocks.

**Lessons.**
- **Play every test sound the way the app hears it.** The gain had been left out of half of the Mono sets, and with it the largest fault of Mono in the app.
- A crutch hides what limps. What had been dropped because it harmed (twelve harmonics) helped once the false strokes were gone; look through this list again when something in front of the engine changes.
- **Ask somebody to defend what you take away.** The reader who had to speak for the old gain found the knocks; no test set holds any that loud.
- **A remedy for one event has to be tried on a row of them.** One knock was mended, and a metronome made a phantom of it. `lab.quick` ticks now, and `gain/tools/ticks.py` holds ticks, beeps and typing.
- **Look at every set, not at the seven where a rule showed most.** The 24 dB had been chosen on those, and the chords that change were not among them.
- The nets of both Poly listeners were taught behind the moving gain. Their rows have to be played anew before the next teaching.

## Poly: the ear of Chromatic taught anew behind the still gain (2026-12-29 to 30, 0.3.1-dev3)

One file of learned numbers is new, `reader_weights.inc`; what it is taught with has changed, the engine has not. Presets and Mono hear as in 0.3.1-dev2.

**Where the tones were lost was asked first**, on the rows of 21 test sets played by 0.3.1-dev2: % of the time in which a tone must be heard.

| | followed at all | the ear says yes | shown |
|---|---|---|---|
| electric, classical guitar | 99.7, 99.2 | 97.2, 95.5 | 98.4, 97.0 |
| hand chimes | 99.6 | 71.8 | 68.6 |
| mbira | 93.3 | **49.9** | 44.7 |
| kalimba | 81.4 | **47.9** | 54.5 |

So it was the ear, not what comes after it. And it had hardly ever been taught such sounds: of 33,000 s of teaching passages 75 % were made strings, 20 % one piano; glockenspiel, balafon, tubular bells and xylophone together 2 %, no passage of bars alone, no attack louder than its tone.

**Why it refused them** (a reviewer took refused looks apart and put the sounds together again without one of their parts, 86 clips, 23,634 looks at true thin tones): 72 % were accepted as they are, 93 % when nothing else sounded, 74 % without the noise of the stroke, 76 % without the tone's own lines below its pitch (neighbours and the box that ring along), 73 % without its upper partials. So it is the company: a tone 10 dB below the loudest one was refused in 52 % of the looks (guitars: 7), one with noise between its lines in 59 %. New passages were made after these measures, not from these sounds (teach.md): `b1` to `b3` bars and tines, in two of them with bundles of partials and neighbours that ring along, `r1` and `r2` recorded struck and plucked instruments in equal shares, `k1` and `k2` knocks, ticks and typing, `v1` vibrato.

**Four mistakes in the lesson itself**, found by two reviewers (one of them Codex) who were asked to look for nonsense before anything was taught:

| What was taught | How much | Now |
|---|---|---|
| the old tone of a string that is fingered anew still sounds: the truth looked back for as long as a look lasts, and found the same string at its old pitch | 6.3 % of all yeses in passages whose chords change (which count three times), 3 to 4 % in long sittings and in real playing | left out from the moment on in which the pitch jumps by more than 60 cents within 20 ms (`JUMP`) |
| tubular bells and timpani: the pitch that is written is one line among several as strong, 0.6 and 1.5 times it | every eighth no was said of such a line; the ear refused 51 to 71 % of these tones although it had been taught them | they teach nothing |
| presets: no tone sounds at the open string, while another string is fingered so that it sounds just there, or somebody else plays that note | 21 % of these noes the second stage had answered with yes, and rightly by the sound | left out, chords that change altogether (for the next time the presets are taught) |
| the second stage never heard of its own most confident noes (below -9), thrown away together with what the rule for silent tones decides | few | only that rule's own -9.0 is thrown away |

| Tried | Result |
|---|---|
| **the ear taught anew** on 2.4 million questions asked behind the still gain, old and new passages, going on from the net of 0.3.1-dev1 | kept, after the next two rows. Mean log loss on 14 test sets 0.083 to **0.077**; true tones refused, mbira 47 to 30 %, kalimba 24 to 13, hand chimes 18 to 12, marimba 21 to 13, classical guitar 9 to 7, electric 6 to 5 |
| **knocks among the lessons** (`k1`, `k2`) | **out, and only a reviewer's scenes showed why.** By every set the ear with them was better, but of a kalimba's tines struck one after another 26 of 100 were never shown (0.3.1-dev2: 11). The net then went on for two epochs without some of the passages: without knocks 14, without the bars that ring along 19, without all with hard strokes 20, with everything 23. It had learned that a hard stroke with a short line behind it is no tone |
| teachers that hear other mixtures of instruments (each by the root of its share; bars and recorded notes three times), one pupil of their mean (Codex's idea) | each alone out: strong on tines, but on the owner's guitar the highest string of a strum, all of whose lines lie on those of lower ones, was refused 14 to 18 % of the time instead of 7. **One pupil of six teachers, four with the plain mixture and two with others**, kept: as good on the guitar as plain ones and better on tines |
| **the second stage taught anew**, twice: on two rounds, and on three with the last ear | out. By the quick scorer 7.39 and 7.39, the old one behind the new ear 7.33; the owner's strums 3.1 and 2.9 with the new ones, 2.3 with the old. It stays as it was in 0.3.1-dev1 |
| the limits for showing and hiding | stay. Everything between 1.5 and 2.5 lies on one curve |
| **by how much the new ear's answers are moved** | -0.65 (0.3.1-dev1 and dev2: -0.5). With -0.5 fewer tones are missed and more are false; the owner's strums 2.7 instead of 2.1 |
| the presets' own ear (`Ear::belief`, told of lines only) taught anew, with all of today's passages | out. Log loss on test sets 0.250 as it was, 0.258 and 0.252 taught anew. What it is told is the limit, not what it has learned |
| **presets go by the ear of Chromatic**, every answer raised by one constant, their second stage taught for it | **promising, not in.** 0.245 to 0.210 on the same questions without teaching anything; played, 836 clips: false strings 1.35 per 100 fewer (electric guitar 3.7 to 1.4), missed +0.6, cost -0.74 [-1.41 -0.09], 10,000 learned numbers and 20 lines fewer. But the reviewer's scenes showed what the score cannot: a ringing string stood without a pitch 6.6 % of the time (1.7), and a hum of 50 Hz lit untouched strings for up to 36 s in four rooms. See open.md, P6 |

What came of it, 0.3.1-dev3 against dev2 (all of it played). While choosing, the first six rows were looked at, the open strings of the classical guitar and, for the last step only, the humming rooms; the others not:

| | 0.3.1-dev2 | 0.3.1-dev3 |
|---|---|---|
| standard sets, mean of 14 | | **-0.62**; proven better `hands` -1.3, `bells` -2.4, `new_plays` -2.0, `new_sums` -2.1; `pegs` +0.9 [-0.9 +3.3]; proven worse none |
| missed: mbira, kalimba, hand chimes, glasses, marimba | 54.1, 39.6, 30.8, 15.8, 19.9 % | **42.2, 28.0, 15.1, 8.5, 16.4 %** |
| the owner's strums, twelve slightly shifted runs; 658 Hz stands, of 48 s | 2.2 | 2.1 (-0.06 +- 0.50); 0.4 s |
| the owner's kalimba: right; strokes never answered | 90.5 %; 5.9 % | 91.6 %; 2.9 % |
| a kalimba, tine after tine, 272 strokes: never shown; three at once, 288 | 11.4; 36.5 % | 13.6 (+2.2 [-3.7 +7.4]); **31.2** (-5.2 [-9.7 -1.0]) |
| strings stopped by the hand, seven sets | | -0.19; `hd` +1.1 [-0.5 +3.0] |
| thirteen guitar scenes: electric, classical | | **-0.49 [-0.87 -0.12]**, -0.20 [-0.52 +0.13] |
| open strings of a classical guitar one after another: cost; the octave of the lowest stands, of 389 s | 2.95; 12.4 s | **1.91** (-1.0 [-1.6 -0.6]); **2.7 s** |
| strings exactly in tune on another's harmonic: missed, or shown though left out | 35.1 | **21.9** (-13.2 [-17.4 -9.0]) |
| after a loud knock: shown; a metronome that beeps on a ringing string: false | 88.2 %; 3.4 % | 89.1 % (+0.9 [0.0 +1.8]); 0.8 % |
| long sittings, mean of eight | 5.8 | 5.5 |
| 37 special situations, mean | 9.0 | 8.9 |
| the same 178 sounds played 25, 50, 75, 100 cents higher (`anew/tools/grid.py`): is a pitch between the piano's notes heard as well? Cost at 0 to 100 | 10.0, 10.3, 10.4, 10.4, 9.8 | **9.8, 9.8, 10.0, 9.8, 10.0**: yes |
| **sealed**: nine sets with new seeds, 788 clips, opened once | 13.8 | **12.1** (-1.7 [-2.4 -0.9]); proven better three, proven worse none |
| **sealed**: eight sets opened for dev1 and dev2, 711 clips | 11.8 | **10.8** (-1.0 [-1.6 -0.5]) |
| the last two rows together, 1,499 clips: missed; false | 10.4; 2.4 | **8.6** (-1.7 [-2.2 -1.3]); **2.8, worse** (+0.4 [+0.1 +0.7]) |
| **sealed**: 35 real accompaniments | 7.0 | **6.4** (-0.6 [-1.0 -0.2]); 0.3.0: 9.6 |

Worse, or not as good as was asked beforehand (`anew/marks.md`):

- **Humming rooms**: lines of a hum stand 37 s of 87 minutes (33 had been asked, dev2 33), wrong tones 1.70 per 100 (1.6; 1.54). Not proven, sitting by sitting: +4.5 s [-13 +22] and +0.16 [-0.08 +0.35], while missed tones fell by 0.21. With the answers moved by -0.8 instead of -0.65 the hums are as in dev2; then the standard sets gain only 0.39, and single tines of a kalimba go dark again (18.0 % never shown, proven).
- **Mbira, more false tones**: 2.3 to 5.3 per 100 on the open sets, 9.9 to 16.2 on the sealed ones: tines beside the plucked one, which do ring along (open.md C17). By the cost 0.3.0 is still ahead there, 43.5 to 49.3, because it shows less.
- **While a peg is turned, a few more wrong tones**: 72 clips of three sets, false 3.4 to 4.9 per 100, cost +1.2 [0.0 +2.6]. Two clips make the larger part of it, an mbira and a steel hand pan, which have no pegs; on the 54 clips of instruments that do 2.2 to 2.9, cost +0.8 [0.0 +1.6]. It is the pitch the string has just left that stands a little longer: 15 s in all 72 clips instead of 11. Strings tuned one after another (`tune`, 12 clips): +0.9 [+0.3 +1.7].
- Very low tones (`low`, 16 clips): +3.7 [+0.4 +9.5]. Very high ones -6.7 [-12.7 -1.8], tones over eight octaves -2.8 [-5.0 -0.9].
- Vibrato as two tones: false 23.0 to 29.6, not proven (C8); the passages of `v1` did not help.
- A steel hand pan in the reviewer's scenes: tones nobody struck stand for 16 s instead of 3. All that were looked at are in the recordings of the single notes, one of them louder than the note itself.

**What to learn from it.** A mean over 21 sets did not show that single tines went dark; eighteen scenes played by a reviewer did, in ten minutes. Such scenes belong to the tests before a last choice (`anew/tools/scenes3.py`, `tines17.py` on the owner's computer).

## Poly: one listener instead of two (2026-12-30, 0.3.1-dev4)

Presets had a listener of their own, `Chorus`. The night before, its ear had been exchanged for that of Chromatic (a trial, never in a test build: false strings 1.35 per 100 fewer), and a reviewer's scenes had shown three faults of the result. **Asked for one cause behind them and behind P1 to P5 of open.md, there was one: the second listener lacked what the first had learned since.** So Chromatic's listener, `Crowd`, was tried on presets as it was, knowing nothing of the strings, its tones near a string kept: false 2.4 per 100 fewer, missed 4.1 more. It only had to be told of the strings.

| Tried | Result |
|---|---|
| **how the listener is told: the ear's answer raised where a string is expected, lowered elsewhere** | kept. 32,000 questions with the truth: log loss 0.282 as it is, lowest 0.183 raised by 2.25; elsewhere 0.046, lowest 0.028 lowered by 2.25. With this alone, nothing taught: cost of eight sets -2.3 |
| the strings as places that are known from the start (as it was tried for 0.2.1) | out. Together with the raised answers it showed far too much (false 3 to 13 per 100): what is remembered is told to the second stage as a fact of its own |
| **one fact more for the second stage, that this is a string; only its 96 weights are taught**, everything else stays | kept. Log loss 0.115 to 0.105, false strings a third fewer at the same number of missed ones. Chromatic is the same to the last digit |
| a second stage of its own for presets | out. Log loss 0.101, no better on the test sets |
| **the lesson weighs a no 1.65 times** | kept. It moves the answers by -0.5, so that presets need no limits of their own |
| **a tone counts in full even if the score does not ask for it** (every line on a harmonic of another; it counted 0.3 before) | kept. The score is the same, but such strings, the B over a low E, are shown 90 instead of 88 % of the time. The score cannot see this; two reviewers did |
| the same one fact for the ear, with 128 weights of its own | out: log loss on test sets 0.148 to 0.144. Where every line lies on a harmonic of another string a quarter of the true ones is refused with it as without it: one look does not tell |
| `trusted` taught about strings as well | out: a ringing string without a pitch 2.8 instead of 3.5 % of the time on the owner's guitar, for one more number to choose |
| **a string that was not heard in the last look is looked for in every hop, and before all others** (Codex) | kept: cost -0.3 for six lines, a hop 5 to 10 % longer. Looking for all strings in every hop: no better, a hop half as long again |
| only one tone accepted in reach of a string (Codex) | no difference. Out |
| strings followed 250 instead of 120 cents from their target | at first for all: strings far out of tune are found (`pegs` -4), and **a reviewer found that a hum at 100 or 120 Hz then lights the A string for good**, that a slack string took the place of its neighbour, and that a tone half way between two strings jumped. So: a string **begins** within 120 cents, and once it is shown it stays that string for 250 |

What came of it, presets of 0.3.1-dev4 against those of dev3 (all of it played). While choosing, the first five rows were looked at and the reviewers' scenes; the others not:

| | 0.3.1-dev3 | 0.3.1-dev4 |
|---|---|---|
| eight open sets, 836 clips, mean cost | 10.43 | **7.76**; `sessions` -4.9 [-8.2 -1.9], `middle` -9.2 [-14.9 -4.5], `sums` -1.7 [-3.1 -0.5]; proven worse none. All clips: missed -0.45, false -1.43 |
| strings stopped by the hand (`stopped`), strings exactly in tune (`tuned`), strings plucked one after another (`picked`; `new_picked`) | 9.9, 6.5, 5.8; 6.9 | **6.5, 2.8, 3.4**, each proven; 7.1 |
| long sittings, 75 minutes; the same in rooms that hum | 9.4; 12.5 | **7.3** [-3.6 -1.0]; **7.3** [-8.9 -2.3] |
| the owner's strums told the strings of a guitar: right, wrong, lit without a pitch, dark | 91.4, 1.3, 2.4, 4.9 % | **93.5, 0.4**, 3.7, **2.5 %** |
| first light after a stroke; more than 10 cents beside | 129 ms; 1.42 % | **114 ms**; 1.25 % |
| a reviewer's sixteen kinds of guitar scenes, 2,276 s of sounding strings: untouched, late or wrong strings lit and strings dark, all together; without a pitch | 451 s; 44 s | **290 s**; **26 s** |
| 43 new kinds of scenes by three reviewers, 5,379 s: untouched strings lit before and after the first stroke, late, wrong, dark, without a pitch | 106, 298, 260, 18, 252, 254 s | **76, 142, 179**, 18, 275, **132 s** |
| a steady machine tone on a string (P1): the untouched string is lit | 86 % of the time | **18 %** |
| held winds and harmonica (P2) lit | 92 % | **99 %** |
| after a loud knock: shown; a stopped string beside a metronome: gone after | 88.8 %; 0.38 s | **91.2 %**; 0.33 s |
| a guitar preset chosen while six strings ring: lit after; dark | 0.69 s; 29 of 84 s | **0.03 s**; **8 s** |
| two strings that beat: more than 6 cents beside both; without a pitch | 1.0 %; 1.9 % | 1.2 %; 0.3 % |
| the strings expected 8 to 33 cents higher or lower, as another A4 has it: another pitch by more than half a cent | 1.4 to 3.3 % of the moments | **0.1 to 2.6 %** |
| **sealed**: eleven sets with new seeds, 1,126 clips, opened once (poly-tests.md) | 8.1 | **6.5** (-1.6 [-2.2 -0.9]); proven better four, **proven worse one**, bars and tines, +4.2 [+0.6 +8.7] |

Worse, or not as good as was asked beforehand (`one/marks.md`):

- **Mbira with a preset**, seen only when the seal was broken: 22.4 to 27.8 (+5.4 [+0.7 +11.0]), missed 16.7 to 24.1 %. It is rows of low tines, 98 to 250 Hz, a semitone or two apart and struck together. The ear does not tell them well: at these strings it refuses 22 % of the true tones and says yes to 14 % of the silent ones, so no constant helps; weights of its own for strings refused more of them, not fewer; a second stage of its own had a lower log loss there (0.329 for 0.355) and a higher one on kalimba, bass and organ. The old listener let more in. What would help is an ear taught with such tines, a round of its own that changes Chromatic as well (C26, C29).
  **The mark had been that no sealed set is proven worse by more than 0.5, so by the marks this was not to go into the app as it is.** It went into a test build all the same, with this said to the owner: everything the app offers with a preset in Poly became better or stayed (guitars, bass, ukulele; its small kalimba in a reviewer's scenes -2.7 s [-8.5 +3.0] of 213), and it offers no mbira.
- **Strings whose every line lies on a harmonic of a lower one that sounds** stay dark longer: 9.6 instead of 7.0 % of their time in the tuning scenes, the octave strings of a twelve-string 13.6 instead of 1.4 of 261 s, in eight strings strummed at once 12.5 instead of 2.4 of 292 s. In the ordinary sets they are lit as often as before (94.0 %, 93.7). It is the price for the false lights of the same places: 0.4 instead of 15.8 s on the twelve-string.
- **The owner's A string stands without a pitch for 10 instead of 3 % of its time**; it is dark for 0.1 instead of 4.8 %.
- On the open sets a Renaissance organ +4.4 [+0.9 +8.3] (8 clips) and bass guitar +5.0 [-0.5 +8.8] (10 clips); on the sealed ones the organ -7.8 [-19.0 +0.1] (10 clips) and the bass **-4.7** [-11.4 -0.8] (35 clips), so that was chance.
- **A hop takes 16 % longer** on the mean of four sets (1.62 to 1.89 ms on the owner's PC; 10 had been allowed), as long as in Chromatic. The slowest clips have become a little faster.
- Beside a fan the slowest tenth of the strings lights after 0.61 instead of 0.25 s.
- Strings below 25 Hz were found every time and are now found about half of the time. No preset of the app has any.

Code: `poly/` 2,051 to **1,530 lines**, 72,935 to 61,524 learned numbers: `chorus.*`, `chorus_weights.inc` and the ear told of lines only (`Ear::belief`, `Ear::propose`, `ear_weights.inc`) are gone.

**What to learn from it.** Three faults of a change, each with a remedy at hand, and five old ones had one cause, a second listener that had been left behind. And again the score did not see what scenes showed: that a listener told of strings in a wide reach takes a hum for one of them, and that strings on others' harmonics go dark (the score does not ask for those).

## Mono: a note that has ended goes (2026-12-30, 0.3.1-dev5)

The owner asked why the display stays long after a note has ended. Two causes. The screen waited 360 ms, above 1150 Hz 950 ms, for a lost note to come back; that was written for an engine that lost notes for moments, and today's does not. And `Listener::remains` looks back 0.68 s and wants eight silent hops: 0.8 s after a clean cut. As it adds up logarithms, a single harmonic held by another string, a hum or a beep kept a note for seconds (M9).

Now the screen waits 150 ms, for reports that come late, and `PitchMeter::stopped` tells an end by itself. From the last 31 hops of the first 12 harmonics it knows how fast each was dying, so how strong it ought to be now. A note was stopped if hardly anything of that is left: every lost harmonic lies 15 times below what was to be expected, or out of sight; they made up 85 % of the note; there are at least two; and all falls multiplied exceed 15. `remains` stays for everything else.

| From the end to the last report of the engine: median; 9 in 10; longer than 1 s | dev4 | dev5 |
|---|---|---|
| 60 made notes, cut off | 0.80; 1.14 s; 13 % | **0.29; 0.95 s; 5 %** |
| 57 stopped by a hand | 0.88; 2.20; 42 % | **0.31; 0.87; 5 %** |
| 25 real stops by the hand on five guitars, recorded by a phone | 1.00; 1.74; 52 % | **0.34; 0.45; 8 %** |
| 58 cut off in a room that hums | 0.78; 1.07; 16 % | **0.33; 0.99; 10 %** |
| 59 stopped while other strings ring | 2.37; 5.52; 76 % | **0.78**; 5.44; 47 % |
| 322 recorded notes cut off, medians: below 320 Hz; 320 to 640; above 1150 | 0.80; 0.70; 0.72 s | **0.30**; 0.63; 0.72 s |
| a string stopped beside a metronome that ticks; beeps; plays a key: medians | 1.09; 1.58; 0.77 s | **0.35; 0.64; 0.43 s** |
| the same low note on the screen, until it begins to go dim | 1.15 s | **0.47 s** |
| **sealed**, new seeds, 60 a kind: cut; hand; others ring; hum: medians | 0.81; 0.86; 1.79; 0.76 s | **0.30; 0.34; 0.69; 0.30 s** |
| **sealed**, 22 real stops in GuitarSet, all of them strummed chords | 0.52 and 0.94 s | 0.39 and 0.74 s |

| Tried | Result |
|---|---|
| counting the harmonics that vanish | ended notes that went on |
| all together fall faster than 50 dB a second | the recorded notes 5.7 instead of 1.35 % blank: a string dies that fast by itself at first |
| **each harmonic against its own pace** (Codex's idea) | kept |
| a fall of 3 times within 3 hops, weighed by energy | cut notes gone after 0.27 s, real stops after 0.24, and the thirteen sets, the scenes and 1,300 beating pairs as before. **It was wrong all the same.** Three reviewers and Codex thought up sounds against the rule itself: a string brushed by a sleeve that rings on 15 dB softer, a singer's next vowel, a slide in "strong", beats of 0.12 Hz. Of 288 such sounds it showed 81.4 % rightly, dev4 93.8 |
| **15 times, and 12 hops to fall** | kept. Reckoned (`end/tools/beat_theory.py`): beats of two strings take a harmonic down by at most 3.4 times in so many hops, whatever their speed; 400 groups of three strings drawn at random by 7. Codex built one of three that reaches 25: one harmonic of it, and one alone does not decide |
| **a harmonic that would not be missed has no vote** | kept. Without it weak harmonics seem to stay, and the deeper fall costs a quarter of a second |
| **falls multiplied**: a harmonic out of sight counts by as much as it must have fallen at least | kept: in a noisy room 0.30 instead of 0.44 s |
| two sums, energy and votes, instead of one share by the root of the size | no better, a line longer |
| one harmonic alone may decide | high notes gone after 0.36 instead of 0.76 s, but 2 to 8 of 150 beating pairs more are lost: harp, marimba and fortepiano carry nearly all their sound in one harmonic, which lies 30 dB down for 0.2 s between two beats. Out; tones with one harmonic end as slowly as before (open.md M10) |
| **what stands there now speaks for the note, though it lay in a valley before** (Codex) | kept. Without it 27 of 60 pairs were lost that Codex had tuned to a standstill just in the valley of the first harmonic; tuned to a standstill anywhere, 0 of 160 |
| **right after a note `creep` may begin another in "strong" too** | kept, for 0.34 s. Slides 92.8 to 95.4 % right. Allowed for 0.7 or 1 s it is 96.8 %, but a fan that starts just then is shown for a second |
| looking whether new tone has come up, as in a bend | the same gain for six lines more, out |
| 7 hops before the fall instead of 10, to catch notes shorter than 0.4 s | 7.6 instead of 0.9 s of Codex's 33 sounds lost |

Worse, or not as good as was asked beforehand (`end/marks.md`):

- **Tones with one harmonic, faint notes and notes shorter than 0.4 s go as slowly as before** in the engine (0.6 to 0.8 s; open.md M10). On the screen the high ones go 0.8 s sooner than they did, because of the shorter wait.
- **Real chords, strummed and stopped again and again**, hardly go sooner, seen only when the seal was broken: the rule needs a note for half a second since its last stroke before it can tell a stop (M10). In fast playing that keeps the display calm.
- **A string stopped while others ring on its harmonics**: half of them still stay longer than a second (0.5 s and 15 % had been asked; M11).
- Of the 288 sounds thought up against the rule 93.7 % are shown rightly instead of 93.8: a singer's quick change of vowel leaves the display blank for 1.5 s in one of 20 scenes, and so does a tone that sinks by more than 23 dB in a third of a second and goes on.
- The sets show more blank: `native` 1.35 to 1.58 %, `vary` 10.9 to 12.9, `order` 9.2 to 10.7. All of it lies after the player's own stop: nothing was lost in 3,247 notes as long as they were above -32 dB, nothing in 440 s of the owner's guitar as long as the string stood 9 dB above the noise (`end/tools/natclass.py`, `ownclass.py`). Where the string had been stopped the old engine named it for another second, and the sets count that as right.
- When a string is damped half a second before it is plucked again, the display goes out in between. Damped for 0.3 s or less it does not.
- 48 lines more in the engine; 25 had been allowed.

Code: Mono 1,291 to 1,339 lines (51 more, 3 fewer); the screen 3 more, 9 fewer. Time for a hop: no difference (1.16 ms on the owner's PC).

**What to learn from it.** Sets and scenes hold what went wrong before, not what a new rule can do wrong. The first form passed every one of them. Before a rule goes into the app, somebody who did not make it has to think up sounds against that very rule, and again after it was mended: the second attack found the standstill and the fan.

## Mono: short notes and damped chords go as well, and what still sounds comes back (2026-12-31, 0.3.1-dev6)

The owner asked to mend what dev5 had left: notes stopped within half a second of their stroke, and chords of an accompaniment that are strummed and damped again and again, still stood for 0.8 s. **One cause.** `PitchMeter::stopped` wanted 10 hops in which the note rings, 12 in which it falls and 9 in which it stays away, all after its adoption: 0.74 s. In real accompaniment the last stroke lies 0.10 to 0.50 s before the end (0.23 in the middle), and a very short note is adopted only after it has ended.

What changed, all in the engine:

- **A young note is asked only for the hops there are, two at least**, and at its beginning the meter looks up in the ring what its harmonics did since the stroke. The fall keeps its 12 hops, so nothing goes dark earlier than 0.6 s after its stroke.
- **The pace is carried on in proportion**: `expected = low * (low / high) ^ (7 / (hops known before the fall - 1))`, for young and old notes alike, instead of the square root.
- **The energy has to go too**: each harmonic's size divided by its number, squared and added up, has to fall to a tenth of what was expected.
- **What was there before the note is not left of it.** `under_` is the quietest of the three seconds before its first stroke, a hum that was shown as a note included. A harmonic as loud as that (0.7 to 1.5 times) is not counted as standing; it may be hidden, as by noise, but does not hold the note.
- **When a note was stopped, what still sounds may take its place** (`resume`). Until now nothing could begin that was not new in the last second, so a string that rang on under a knock, a voice or a stopped note stayed dark until its next stroke. For a second after a stop the last 0.27 s are compared with the loudest of the three seconds **before that note began**; where the last four strings struck have harmonics, with what stood there before *them*. What comes up may be five times softer than the note at its loudest, and 20 dB more after a second; another string that rings on as loud as before may be as soft as it likes. It may be the same note: then the decision is taken back. In "strong" this replaces the allowance of dev5.

| Median; 9 in 10, from the end to the last report of the engine | dev5 | dev6 |
|---|---|---|
| 60 scenes a kind: a note cut off 0.08 to 0.6 s after its stroke | 0.79; 0.96 s | **0.40; 0.50** |
| the same, damped by the hand, a soft rest rings on | 0.79; 1.33 | **0.39; 0.62** |
| chords strummed and damped again and again | 0.76; 1.02 | **0.40; 0.73** |
| real accompaniment (60 recordings of GuitarSet, 27 minutes, by microphone, the pickup of every string as the truth), 39 ends followed by more than 0.6 s of silence | 0.64; 1.12 | **0.31; 0.57** |
| there, how much of the silence from 0.45 s after an end on something stands | 69 % | **22 %** |
| **sealed**, opened once: 40 scenes a kind, cut; damped; chords | 0.79; 0.97, 0.78; 1.29, 0.58; 1.10 | **0.38; 0.49, 0.38; 0.77, 0.39; 0.74** |
| **sealed**, 36 more recordings, 33 ends; something stands in the silence | 0.75; 0.92, 66 % | **0.38; 0.69, 25 %** |
| short notes laid into the owner's own room; something else (its hum) stands, of 347 s | 0.77; 1.14, 2.6 s | **0.45; 0.98**, 0.3 s |
| on the screen, the last of some short notes | 1.0 to 1.2 s | **0.73** |

| What still sounds, and what does not | dev5 | dev6 |
|---|---|---|
| ordinary playing in a room that hums (`ordinary9.py`: guitar, ukulele, voice, bow, scales, strums), 252 damped sounds: how many stand for more than a second, standard; "strong" | 39; 6 | **2; 1** |
| a string under one to three louder ones that are struck and damped over it: shown afterwards | 2 % of the time | **75** |
| the same with a string that was tuned before | 0 % | **75** |
| a string while somebody speaks | 33 % | **49** |
| held tones that suddenly become 14 to 32 dB softer | 83 % | **97** |
| strings whose high harmonics alone are damped: dark | 39 of 632 s | **0** |
| **sealed**, 320 scenes of sounds that go on: more darkness than dev5 | | **0.0 s**, no scene worse |

| Tried | Result |
|---|---|
| a second, shorter fall of 4 hops beside the one of 12 | ends after 0.28 s. **But the display flickers**: with a stroke every 0.7 s it went dark in 100 of 140 pauses, now in none |
| the meter begins to follow the pitch at the stroke, too (nine lines fewer) | the attack spoils the pitch: settled within 2 cents after a turn of the peg 91.0 instead of 97.3 %, `glide` 12.5 instead of 9.5 % beside |
| the square root of dev5 for the pace of a young note | 12 of 3,247 recorded notes let go at -20 to -32 dB (pizzicato of a double bass): what falls fast from the first hop on proves nothing. The same remedy saved strings under a knock |
| votes of the harmonics alone | **a string whose high harmonics are damped while the first rings on goes dark**: a hand beside the bridge. Found by Codex and by a reviewer; `dev5` did it too, once in 25 such strings, the first form once in 4. With the energy never (0 of 266) |
| energy alone, without votes | twice as many of the 288 older sounds lost |
| the energy has to fall to a hundredth | a hum at the first harmonic held the note for good: in a room that hums near the pitch of the string 68 of 252 damped sounds stood for more than a second, `dev5` 39 (Codex, eighth time, with ordinary sounds only). A tenth is enough (0 of 240 strings with damped highs go dark, `dev5` 18) |
| the loudest of the three seconds before is not left of the note | soft notes after a quick run went dark: right 56 instead of 99 % of the time |
| the same, but it only hides, as noise does | right again, but chords struck again and again hid each other: 25 instead of 16 % of them stood for more than half a second |
| **the quietest of them hides and does not count** | kept: 3 of the 252, everything else as before; 80 rows of beating courses struck in turns the same as `dev5` |
| all that is softer than before the note counts as the old sound | a string struck where a tone of its own pitch had sounded for seconds went dark half a second later, 2 of 25 recordings. Only what is **as loud** as before counts: 1 of 25, and 1 of 120 made scenes (`overtone.py`) |
| a harmonic that stays steady within 1.5 times is still there (Codex) | kept muted short notes for 0.85 instead of 0.54 s (9 in 10); what it saved comes back by `resume`. Out |
| the whole sound has to fall by 20 dB (Codex) | saves some chords, because the old name stays while other strings ring: right names lost 4 s fewer, wrong ones 5 s more in 27 minutes. Out |
| **asking what else sounds**, in the hop of the let-go, at every end | pull-offs, trills, strings under a voice come up at once. **But a hum was accepted again every eight hops, for ever** (Codex): `remains` said it is gone, the question said it is there. Now only after a stop |
| what sounds, compared with the quietest the room has been | two fans in turns, a beating hum: taken up 42 times in a row (Codex, second time) |
| compared with the look just before the note, without the harmonics of the string shown before | a steady hum of 180 Hz under strings of 90 and 196 Hz came up after them, 40 of 41 times (Codex, third time). With the quietest from before that string put back: none of these, but a hum that beats, 19 of 19, and an old tone kept a new one away (Codex, fourth time) |
| **compared with the loudest of the three seconds before; beneath the strings struck of late, with what was there before them** | kept. None of 92 steady or beating hums that were there before the playing (`dev5` 10). And a string under one to three louder ones is shown afterwards in 52 % of the time instead of 21, when four strings are remembered and not one; six are no better than four |
| the same, for all that is shown, and without an end | a hum shown as a note and then struck at its own pitch counted as a string from then on, and so did strings from before a long rest: the hum came up after the next note in 83 of 109 such sounds (Codex, sixth time). A string struck there gets a memory of its own, and a second of silence empties it: 3 of 109. Its **room** must not be made anew with it: a string struck where a tone had sounded for seconds then went dark too early, 20 of 32 (Codex, seventh time) |
| for 0.34 s, five times softer at most | **a held tone that suddenly becomes 14 to 32 dB softer stays dark until the next stroke**: 4 of 24, in `dev5` as well. For a second, the softer the later: 0 of 24, and nothing else moved in real playing, in noise or in the owner's room |
| **another string that rings on as loud as before may be as soft as it likes** | kept: 75 instead of 52 %. Without "another" the soft rest of a string struck twice and then damped stood for 1.9 instead of 0.5 s |
| in "strong", only what has stood there all the time since the stop | keeps out a fan that begins in that second; but a string in a valley between two beats stays dark for good. Out |

Worse, or not as good as was asked beforehand (`short/marks.md`):

- **Darkness while strings sound** in real accompaniment: 1.47 to 2.00 % of the time, 45 to 83 gaps (1.67 % and 50 had been allowed; sealed 1.55 to 1.86, 31 to 46). By the pickups: of 31 s newly dark no string sounds in 16, the named string had ended in 6.5, and it sounds in 6.8, 5.4 of them within 0.15 s of its new stroke, which always takes that long to be recognized and was only covered by the old name. Names of strings that ended long ago and darkness together became less (112 to 95 s; sealed 74 to 65).
- **A chord struck 0.2 to 1 s after a damped one is named late**: rightly in 68 instead of 75 % of its time, a wrong name in 10 instead of 15, nothing in 22 instead of 10 (open.md M13).
- With short notes a second apart the display goes dark between the strokes, in 134 of 140 pauses instead of 53. That is what was asked for; up to 0.7 s it stays as calm as before.
- A string struck again within half a second and 24 dB or more softer is dark for 0.3 to 0.5 s (3 of 60 scenes), and so is a tone that falls to a far softer level in its first moments.
- `native` 1.58 to 2.12 % blank: 0.7 s in two notes at -20 to -26 dB (pizzicato of a double bass), 0.2 s down to -32, the rest below.
- A slide in "strong" is followed as badly as before dev5 (92.8 instead of 95.4 %): its allowance let a fan in and is gone.
- A hum or a fan that begins while strings are played (open.md M12). A string struck where a tone of its own pitch had sounded for seconds, as with the guide tone: 1 of 25 recordings and 1 of 120 scenes go dark too early.
- The middle of the cut notes is 0.40 s; 0.35 had been asked.
- **86 lines more in the engine; 20 had been allowed.** About 25 of them let the short notes go, the rest brings back what still sounds and keeps hums out of it. The chords of Guitar-TECHS that were to be part of the sealed test said nothing: no chord in those 16 recordings is stopped.

Code: Mono 1,339 to 1,425 lines. Time for a hop: 2.36 ms in accompaniment as before, 0.98 instead of 0.92 with short notes, 1.27 instead of 1.34 with chords (owner's PC); the longest hop is no longer than before.

**What to learn from it.** Letting go sooner turns a wrong name into darkness, and darkness is a miss when something still sounds. Three people who attacked the first form said the same in different words ("nothing brings back a string that is still ringing"), and that remark was worth more than the rule itself: it mended a fault that every version had. The mending then had faults of its own, a new one each time it was attacked, eight times over, and no set and no scene had shown any of them. As long as each was mended for itself, the next was waiting; when the memory behind them was made anew ("what stood there before, and what has been struck since"), most of them went together, and something was won that nobody had asked for. Attack, mend, attack again; when several faults point at one place, rebuild that place; and ask for **ordinary** sounds as well: the one attack that was told to stay with tuning, scales and chords in a humming room found the fault that mattered most.

## The app and its surroundings

- A screen recording on the same phone weakens what the microphone hears. Two "misses" reported that way were none.
- The microphone gives different sizes of blocks on different phones. The gain in front of the engine depends on them a little, so results move by fractions of a point.
- Android may choose a plugged-in device even if the built-in microphone is asked for by its type. The app therefore asks for it by its id.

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
| larger nets | nothing |
| memory of doubtful places | dropped. Only places where a tone was surely heard are kept |
| a remembered place that goes along with its string by one more rule | tunings a little better, strings wound up worse |
| a place only from tones that were really struck again | better in one class, worse in ordinary passages; the second stage was taught with the other kind. To be tried again with a full round of teaching |
| judging the room line by line | listening that begins in the middle gets better, a hum from the start brings 12 false per 100 |
| teaching a preset not to light for decoys (tones beside its strings) | decoys 9.2 to 2.0 %, but missed strings 1.9 to 3.6 % and cost 7.4 to 8.5 |
| learning the room also while something is lit | cures a machine tone only if the first pluck comes later than 3 s |
| a range of 240 cents around each string instead of 120 | twice the false lights; 65 instead of 120 gained nothing |
| shown above 2.2 instead of 2.5 | missed -0.6, false +0.4: a matter of taste |
| teaching bells and bars alone | second stage: nothing; ear: a little better there, a little worse elsewhere |

## The app and its surroundings

- A screen recording on the same phone weakens what the microphone hears. Two "misses" reported that way were none.
- The microphone gives different sizes of blocks on different phones. The gain in front of the engine depends on them a little, so results move by fractions of a point.
- Android may choose a plugged-in device even if the built-in microphone is asked for by its type. The app therefore asks for it by its id.

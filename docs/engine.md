# How the engine listens today

This describes app 0.3.1-dev6, a test build of 2026-12-31 (released is 0.3.0; from 0.3.1-dev1 on Chromatic Poly has another ear, from 0.3.1-dev2 on the gain stands still, which all modes hear, from 0.3.1-dev3 on that ear was taught behind the still gain, from 0.3.1-dev4 on one listener does all of Poly, 0.3.1-dev5 and dev6 let go of a stopped note in Mono sooner); where something changed since 0.2.1, the text says from which build on. The sources are in the app's repository under `app/src/main/cpp`; all file names below start there. The head of every class says the same in fewer words. Where this text and the code disagree, the code is right.

## The way of the sound

```
microphone (Oboe, 48 kHz) - times 15.5 - queue - Tuner::push
   FrontEnd: down to 12 kHz, into a ring that holds 1.4 seconds; one hop every 23.8 ms (42 a second)
        Mono: Listener (which note?) -> PitchMeter (how high?) -> name
        Poly: Crowd (which tones, how high?) -> strings of the preset, or names in Chromatic
   Frame: what the screen is told
```

- **Nothing in front of the engine changes with time** (from 0.3.1-dev2 on). The sound is multiplied by 15.5 (built-in microphone) or 22 (external device) and by nothing else (`onAudioReady` in `android_jni_bridge.cpp`); of an external device with two channels both are added (times 0.7, so that one of them alone loses 3 dB). The factor is there for the gate, which goes by an absolute level, and for one floor in `Evidence` (1e-7); everything else compares a sound with itself, so loud and soft sound are heard alike (`lab.quick` checks that). The ring therefore holds up to 22 times full scale, and `FrontEnd` cuts only at 32.
- Up to 0.3.1-dev1 this gain gave way before the sound would clip and came back at 133 dB a second (`applySmoothPreGainBlock`). tried.md tells what that did. `lab/engine.py` plays older versions of the app with their own moving gain, which it cuts out of their sources, and newer ones with the factor alone.
- Sound at 44.1 kHz comes down to 14.7 kHz. Nothing above 5300 Hz is analysed.
- One look lasts 0.34 seconds. That decides what can be told apart in a single look: two lines closer than 4 Hz are one, and only from about 6 Hz on they are surely two. (The ear of Poly also sees one of 0.68 s.)
- Everything that listens knows hertz only. **Note names, presets and A4 come in after the listening.** Mono keeps this rule exactly: with another A4 its frequencies are the same to the last digit.

Both modes use `dsp/front_end`, and `dsp/strikes`, which finds **strikes**: every 5 ms it looks at the energy in 8 bands and measures how much all of them rose together (mean of the logarithms). Above 0.20 it may be a strike, above 1.00 it is surely a pluck. A strike is known about 40 ms after it began. From `mono/yardstick` Poly takes only small tools (`RealFft`, `noiseOf`, `orderOf`, `placeOf`).

## The scale of Mono

`Lines` picks the clear lines of a spectrum and notes for each how much of it was not there a moment ago (`novel`). `Yardstick`, the **scale**, says in one number how well a note explains these lines.

It is the heart of Mono. For a note in question it writes down 104 numbers: how loud each harmonic is, how far beside its place, how new, whether lines lie between the harmonics, and so on. All of them are **relative to that note**, so every pitch is measured alike. A small net (104-64-32-1, 8,833 numbers) turns them into log odds between "this note" and "no such note". It was taught with recordings (teach.md).

## Mono

`mono/listener` is the **one place that decides which note sounds**. Three principles:

1. **A note begins with sound that is new.** The noise of the room and strings that still ring are no news, however loud they are. What was there just before the strike is taken off.
2. **It is shown as soon as the new sound speaks clearly enough for it.** Everything heard afterwards keeps counting for or against it.
3. **It lasts as long as its own harmonics are heard.**

A note can appear or change in three ways:

| Function | When | How sure it has to be |
|---|---|---|
| `answer` | after a strike: from 80 ms after it, for at most 0.7 s | 0.70 |
| `live` | a shown note is replaced by a better one | 0.60, and ahead by 1.0 in log odds |
| `creep` | sound that comes without a pluck (winds, bows, slurs) and was not there in the last 1.3 s; from 0.3.1-dev2 on also while a weak rise still waits for its answer | 0.80; with noise blocking "strong" this way is closed while nothing is shown |
| `resume` | from 0.3.1-dev6 on: what still sounds when a note was stopped, for a second (below) | 0.80, in "strong" as well |

- A string that is struck again may not look like new sound. `PitchMeter::wentOn` follows its phases through the strike and tells how probably it simply went on ringing.
- **A knock may drown a note** (from 0.3.1-dev2 on). A finger on the phone's glass is 30 to 45 dB louder than a string. As long as a pluck-like rise and an older note are both in the look, silence does not count against the note, but only for 0.7 s after it was last heard in a look without a knock: a row of knocks, like the ticks of a metronome, is no excuse for longer. What is left of a note is always compared with the noise of the very same look.
- **A weak rise (below 1.00) is no pluck.** What it says of the shown note, or of one of its first twelve harmonics, is taken for that note swelling and changes nothing. (From 0.3.1-dev2 on. Before, the note itself began anew at every such rise, and all harmonics counted; far up every third pitch lies on one by chance.)
- Whether a note is over is decided by `remains`, which takes 12 harmonics together. Eight hops (0.19 s) with nothing left end it. As it looks back 0.68 s, that is 0.8 s after the end.
- **A note that was stopped goes sooner** (from 0.3.1-dev5 on). `PitchMeter::stopped` compares each of the first 12 harmonics with what it ought to be by now, had it gone on dying at its own pace, and a quarter of a second after they have fallen 15 times below that the note goes. Beats cannot do it: in so many hops two strings take a harmonic down by at most 3.4 times. A harmonic that would not be missed, because it lies near what can be seen, has no vote; what still stands speaks for the note; one harmonic alone does not decide. From 0.3.1-dev6 on the energy has to go too, the lower harmonics counting for more: a hand beside the bridge stops all but the first harmonic, and that may be most of the sound. And what was there before the note's first stroke (`under_`, the quietest of three seconds) does not count as left of it: a hum at its pitch may hide a harmonic, as noise does, but no longer holds the note.
- **A young note is judged by the hops there are** (from 0.3.1-dev6 on). `known_` counts them. When a note is adopted, the meter looks up in the ring what its harmonics did since the stroke; with two hops before the fall it can tell an end. As the fall keeps its twelve hops, nothing goes dark earlier than 0.6 s after its stroke, so fast playing does not flicker.
- **When a note was stopped, what still sounds may take its place** (`resume`, from 0.3.1-dev6 on): a string that rings on under a knock, a voice, a pull-off, the next string of a damped chord. The last 0.27 s are compared with what stood there before the ended note began (`stood_`): the loudest of the three seconds before it, so the hum of the room stays out, one that beats too. Where the last four strings struck have their harmonics (`rang_`; the last one follows the pitch while it is tuned), `stood_` is what was there before *them*, so they may come back. What is much softer than the ended note was at its loudest has to wait: five times softer may come at once, 50 times after a second. Another string that rings on as loud as before that note need not wait.
- The gate counts **only for the beginning of a note**. A note that is shown is not cut off when it gets much softer.

`mono/pitch_meter` measures how high the note is, nothing else.

- It looks at the last 80 ms (4 periods for low notes) and measures the momentary frequency of up to 24 harmonics.
- Three opinions are followed side by side, "it rests", "it is being tuned" and "it is suddenly somewhere else", and mixed by how likely they are. So the reading is steady at rest and quick while a peg is turned.
- **Valleys of beats:** the fainter a harmonic is beside its own best, the less it is believed (`faint` in `doubt`). That is why a frequency that jumps in the valley is not taken for tuning. It is not a condition of its own.
- It also learns how far every harmonic stands beside its place (stiffness of the string, and habits of its own).

`MonoEngine::name` puts the name on last: the nearest semitone, the nearest string of a preset, or the string the user has locked. Between two names it changes only after 56 % of the way.

Size: `mono` and `dsp` together have 1,295 lines and 107 `if`. The engine before it (0.1.1-dev18) had 14,002 and 2,186.

## Poly: `poly/crowd`

**One listener does all of Poly** (from 0.3.1-dev4 on). In Chromatic it knows nothing beforehand. With a preset it is told where the strings may lie, and nothing else is different. (Up to dev3 presets had a listener of their own, `Chorus`, with an ear and a second stage of its own, 500 lines. It lacked what the other had learned since: to learn a room while something sounds, to begin with the first look, to hear that a string was stopped, to know tones that belong to no string.)

**One look.** Up to 72 lines are picked from it (`Score`). Every clear line may be harmonic 1 to 12 of some tone; that gives the candidates, from 25 to 4400 Hz (the strings of a preset may lie outside; below 25 Hz they are heard about half of the time). Tones are accepted one after another: the most believable first, beginning with those accepted a moment ago, then the next one is asked **beside those already accepted**. That is how the harmonics of one tone are kept from posing as another tone. Whether a tone sounds is answered by two things together:

- `Reader`, **the ear** (from 0.3.1-dev1 on), a small net that reads the sound itself. To the ear before it nothing existed that was not picked as a line, and the limit for a line is made from the music itself, so in a full chord the soft lines are not on the list. `Reader` looks at the spectrum around each of 16 harmonics, whether a line was picked there or not. 41 numbers for each, all in decibels beside the tone's strongest line:
  - 13 places of the usual look (0.34 s), 13 of one of 0.68 s with twice as fine a spectrum, in which lines 2 to 4 Hz apart part, and 7 of the last 0.15 s;
  - what was there before the last strike; whose harmonic the place is as well (1 / its number), how loud that tone is and what it is likely to sound there (`Ear` reckons this from the lines);
  - what stands half and a third of the way to the harmonics beside it. If a lower tone sounds there, something does.

  One small net (41-32-16), the same for all 16 harmonics, reads them; so every question teaches it sixteen times. A second one (282-128-48-1) weighs the 16 times 16 numbers together with 26 facts on the tone as a whole (`Ear::describe`).
- `Evidence`: physics, nothing learned. One walk up the spectrum that measures how much better the sound is explained with this tone than without it. The pitch comes from here too. Its written odds count one tenth beside the ear.

**Many looks are put together.** A tone that is half believed is followed (up to 40 of them). A second net (`later`, 26 facts) says whether it sounds now: it is shown from log odds of 1.5 on and hidden below -0.5. A third (`trusted`) says whether its pitch is right within 10 cents. If not, the tone is `unmeasured`: it sounds, but how high is not known. The second stage is **not told what was shown.** Otherwise it hears itself and believes it: false tones went from 1.8 to 7.3 % when it was told. (Except for one number: how many tones are shown, itself among them.)

- **It remembers places.** Where a tone was surely heard, one is more likely to sound again. Places are kept in hertz, not as note names, and move along when the string is tuned. (From 0.2.2-dev1 on a place is worth 0 to 1 and half of that after 10 s; the second stage is told what this place is worth and the sum of all.) But three looks without a single line of its own end a tone, whatever is remembered. Without this rule a ghost stays at the old place while a peg is turned.
- **It begins with the first whole look**, 0.34 s after the first sample that is not zero (up to 0.3.0 after 0.68 s). What rings when listening begins is shown at once.
- **It learns the room.** Only what stays as loud as it is while nothing is shown is taken for the room and taken off. (From 0.3.1-dev1 on in the first second also while something is shown: that may turn out to be a hum.) What fades or swells is not the room. (From 0.2.2-dev1 on lines that are known stay known while they are still there: a hum wavers. Three seconds of quiet are needed to learn it; from dev2 on one second will do once something was played, because the breaks of a player are no longer.)
- **From 0.2.2-dev2 on it hears that a string was stopped** from the mean loudness of the first eight harmonics beside its own best (`Tone::whole`). A hand takes them all at once, while the strongest line alone may be another string's as well.
- **A look in which a knock hides a tone tells nothing of it** (from 0.3.1-dev2 on, `Ear::hidden`): for half a second after a strike, if the tone was seen until then and every place of its first eight harmonics is covered up to 12 dB below its strongest line. A new chord covers the old one just as well, so more than that leaves phantoms where chords change.
- Two tones closer than 40 cents count as one. In Chromatic at most 8 tones reach the screen.

**With a preset** (`Crowd::expect`, `PolyEngine::configure`):

- A string is expected within 120 cents of its target, but never beyond half way to the next one. Only there it begins to be shown. **Then it stays that string while it is turned**, as far as 250 cents from its target, whatever else lies there. (To let strings begin anywhere in those 250 cents was tried: a hum at 100 or 120 Hz then lights the A string for good.) All other tones are heard as before, beside the strings, but not shown.
- Where a string is expected, or is being followed, the ear's answer is raised by 2.25 (log odds), everywhere else it is lowered by as much. Both were measured: on 32,000 questions the answers are then right on the mean. **That is all the listener is told of the tuning. How near a string is to its target does not count**, because nobody may assume that it is in tune.
- The second stage hears one fact more, that this is a string. Its 96 weights are the only ones that were taught with presets; in Chromatic the fact is 0 and everything is as without it, to the last digit.
- A string that was not heard in the last look is looked for in every hop and before all others. (New tones elsewhere: in every fourth hop and right after a stroke.)
- Strings with nearly the same target (within 40 cents) are one. Which of them sounds cannot be heard, so all are shown as `ambiguous`.
- Going from Chromatic to a preset or back the listener begins anew: the places it remembers speak against strings nobody played there.

Learned numbers: `reader_weights.inc` (44,817; up to 0.3.0 `crowd_ear_weights.inc`, 10,369 numbers and from 0.2.2-dev3 on 17,089), `crowd_weights.inc` (7,874; 0.3.0 7,650, 0.2.1 1,842).

## Time it takes

| one hop | this PC | Galaxy S24 Ultra |
|---|---|---|
| Mono | 1.1 to 1.6 ms | not measured |
| Poly, 0.3.0: preset | 1.1 to 3.2 ms | not measured |
| Poly, 0.3.0: Chromatic | 1.1 to 2.6 ms | 4 to 7 ms on average, at a low clock |

0.3.1-dev1 takes longer in Chromatic. On this PC, 0.3.0 and it: real guitar 2.7 and 3.2 ms a hop, `sessions` 2.0 and 2.5, `new_plays` 1.7 and 2.5, `bells` 0.9 and 1.5; with twelve stiff strings at once about 1.5 times as long. With a preset 0.3.1-dev4 takes about as long as in Chromatic, 16 % longer than dev3 did: `sessions` 2.4 (2.35), `sums` 1.9 (1.8), `new_sums` 1.8 (1.5), `bells` 1.4 ms (0.9); the slowest clip 3.0 (3.3). **Not measured on a phone yet.**

A hop has 23.8 ms. With 0.3.0's engine on a tablet (Xiaomi 25099RP13G, 2026-12-28) Poly in Chromatic took 2.4 ms a hop with up to eight tones, 99 of 100 hops under 7.0, the slowest 10.2, and gave the same numbers as on the PC in all of 6,713 hops.

## Settings that do nothing

`InputProfile` and `ResponseMode` are read from saved settings and used by neither mode. They are left over from the old engine.

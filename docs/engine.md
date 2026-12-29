# How the engine listens today

This describes app 0.3.1-dev3, a test build of 2026-12-30 (released is 0.3.0; from 0.3.1-dev1 on Chromatic Poly has another ear, from 0.3.1-dev2 on the gain stands still, which all modes hear; dev3 has the code of dev2 and one new file of learned numbers, the ear of Chromatic); where something changed since 0.2.1, the text says from which build on. The sources are in the app's repository under `app/src/main/cpp`; all file names below start there. The head of every class says the same in fewer words. Where this text and the code disagree, the code is right.

## The way of the sound

```
microphone (Oboe, 48 kHz) - times 15.5 - queue - Tuner::push
   FrontEnd: down to 12 kHz, into a ring that holds 1.4 seconds; one hop every 23.8 ms (42 a second)
        Mono: Listener (which note?) -> PitchMeter (how high?) -> name
        Poly: Chorus if there is a preset, Crowd in Chromatic
   Frame: what the screen is told
```

- **Nothing in front of the engine changes with time** (from 0.3.1-dev2 on). The sound is multiplied by 15.5 (built-in microphone) or 22 (external device) and by nothing else (`onAudioReady` in `android_jni_bridge.cpp`); of an external device with two channels both are added (times 0.7, so that one of them alone loses 3 dB). The factor is there for the gate, which goes by an absolute level, and for one floor in `Evidence` (1e-7); everything else compares a sound with itself, so loud and soft sound are heard alike (`lab.quick` checks that). The ring therefore holds up to 22 times full scale, and `FrontEnd` cuts only at 32.
- Up to 0.3.1-dev1 this gain gave way before the sound would clip and came back at 133 dB a second (`applySmoothPreGainBlock`). tried.md tells what that did. `lab/engine.py` plays older versions of the app with their own moving gain, which it cuts out of their sources, and newer ones with the factor alone.
- Sound at 44.1 kHz comes down to 14.7 kHz. Nothing above 5300 Hz is analysed.
- One look lasts 0.34 seconds. That decides what can be told apart in a single look: two lines closer than 4 Hz are one, and only from about 6 Hz on they are surely two. (From 0.3.1-dev1 on the ear of Chromatic Poly also sees one of 0.68 s.)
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

- A string that is struck again may not look like new sound. `PitchMeter::wentOn` follows its phases through the strike and tells how probably it simply went on ringing.
- **A knock may drown a note** (from 0.3.1-dev2 on). A finger on the phone's glass is 30 to 45 dB louder than a string. As long as a pluck-like rise and an older note are both in the look, silence does not count against the note, but only for 0.7 s after it was last heard in a look without a knock: a row of knocks, like the ticks of a metronome, is no excuse for longer. What is left of a note is always compared with the noise of the very same look.
- **A weak rise (below 1.00) is no pluck.** What it says of the shown note, or of one of its first twelve harmonics, is taken for that note swelling and changes nothing. (From 0.3.1-dev2 on. Before, the note itself began anew at every such rise, and all harmonics counted; far up every third pitch lies on one by chance.)
- Whether a note is over is decided by `remains`, which takes 12 harmonics together. Eight hops (0.19 s) with nothing left end it.
- The gate counts **only for the beginning of a note**. A note that is shown is not cut off when it gets much softer.

`mono/pitch_meter` measures how high the note is, nothing else.

- It looks at the last 80 ms (4 periods for low notes) and measures the momentary frequency of up to 24 harmonics.
- Three opinions are followed side by side, "it rests", "it is being tuned" and "it is suddenly somewhere else", and mixed by how likely they are. So the reading is steady at rest and quick while a peg is turned.
- **Valleys of beats:** the fainter a harmonic is beside its own best, the less it is believed (`faint` in `doubt`). That is why a frequency that jumps in the valley is not taken for tuning. It is not a condition of its own.
- It also learns how far every harmonic stands beside its place (stiffness of the string, and habits of its own).

`MonoEngine::name` puts the name on last: the nearest semitone, the nearest string of a preset, or the string the user has locked. Between two names it changes only after 56 % of the way.

Size: `mono` and `dsp` together have 1,295 lines and 107 `if`. The engine before it (0.1.1-dev18) had 14,002 and 2,186.

## Poly: what both listeners share

Up to 72 lines are picked from one look (`Score`). Tones are accepted one after another: the most believable first, then the next one is asked **beside those already accepted**. That is how the harmonics of one tone are kept from posing as another tone.

Whether a tone sounds is answered by two things together:

- `Ear`: a small net. It sees for every harmonic how loud it is, how loud the other tones are likely to be at that place, how far off, how new, and more. (From 0.3.1-dev1 on Chromatic has an ear of its own, `Reader`, see below; it still takes from `Ear` what is said of the tone as a whole.)
- `Evidence`: physics, nothing learned. One walk up the spectrum that measures how much better the sound is explained with this tone than without it. The pitch comes from here too.

Then **many looks are put together.** A second net (`later`) says whether the tone sounds now, a third (`trusted`) whether its pitch is right within 10 cents. If the pitch cannot be trusted, the tone is `unmeasured`: it sounds, but how high is not known.

The second stage is **not told what was shown.** Otherwise it hears itself and believes it: false tones went from 1.8 to 7.3 % when it was told. (Except for one number: how many tones are shown, itself among them.)

## Poly with a preset: `poly/chorus`

- For every string it searches within 120 cents of the target, but never beyond half way to the next string.
- Up to three likely places a string and the ideas already followed are candidates. After the first choice all strings are asked twice more.
- Strings with nearly the same target (within 15 cents) are one voice. Which of them sounds cannot be heard, so all are shown as `ambiguous`.
- Learned numbers: `ear_weights.inc` (124 inputs, 10,113 numbers), `chorus_weights.inc` (1,410).

## Poly in Chromatic: `poly/crowd`

It knows neither targets nor an instrument.

- Every clear line may be harmonic 1 to 12 of some tone; that gives the candidates, from 25 to 4400 Hz.
- **Its ear reads the sound itself** (`poly/reader`, from 0.3.1-dev1 on). To the ear of the presets nothing exists that was not picked as a line, and the limit for a line is made from the music itself, so in a full chord the soft lines are not on the list. `Reader` looks at the spectrum around each of 16 harmonics, whether a line was picked there or not. 41 numbers for each, all in decibels beside the tone's strongest line:
  - 13 places of the usual look (0.34 s), 13 of one of 0.68 s with twice as fine a spectrum, in which lines 2 to 4 Hz apart part, and 7 of the last 0.15 s;
  - what was there before the last strike; whose harmonic the place is as well (1 / its number), how loud that tone is and what it is likely to sound there;
  - what stands half and a third of the way to the harmonics beside it. If a lower tone sounds there, something does.

  One small net (41-32-16), the same for all 16 harmonics, reads them; so every question teaches it sixteen times. A second one (282-128-48-1) weighs the 16 times 16 numbers together with 26 facts on the tone as a whole. The written odds of `Evidence` count one tenth beside it (three tenths before).
- It begins with the tones accepted a moment ago. A tone that is half believed is followed (up to 40 of them), shown when it is sure enough (log odds 2.5, from 0.2.2-dev1 on 2.25) and hidden below -0.25 (-0.5).
- **It remembers places.** Where a tone was surely heard, one is more likely to sound again. Places are kept in hertz, not as note names, and move along when the string is tuned. (From 0.2.2-dev1 on a place is worth 0 to 1 and half of that after 10 s; the second stage is told what this place is worth and the sum of all.) But three looks without a single line of its own end a tone, whatever is remembered. Without this rule a ghost stays at the old place while a peg is turned.
- **It begins with the first whole look**, 0.34 s after the first sample that is not zero (up to 0.3.0 after 0.68 s). What rings when listening begins is shown at once.
- **It learns the room.** Only what stays as loud as it is while nothing is shown is taken for the room and taken off. (From 0.3.1-dev1 on in the first second also while something is shown: that may turn out to be a hum.) What fades or swells is not the room. (From 0.2.2-dev1 on lines that are known stay known while they are still there: a hum wavers. Three seconds of quiet are needed to learn it; from dev2 on one second will do once something was played, because the breaks of a player are no longer.)
- **From 0.2.2-dev2 on it hears that a string was stopped** from the mean loudness of the first eight harmonics beside its own best (`Tone::whole`). A hand takes them all at once, while the strongest line alone may be another string's as well.
- **A look in which a knock hides a tone tells nothing of it** (from 0.3.1-dev2 on, `Ear::hidden`, presets as well): for half a second after a strike, if the tone was seen until then and every place of its first eight harmonics is covered up to 12 dB below its strongest line. A new chord covers the old one just as well, so more than that leaves phantoms where chords change.
- At most 8 tones reach the screen. Two tones closer than 40 cents count as one.
- Learned numbers: `reader_weights.inc` (44,817 numbers; up to 0.3.0 `crowd_ear_weights.inc`, 128 inputs, 10,369 numbers and from 0.2.2-dev3 on 17,089), `crowd_weights.inc` (7,762; 0.3.0 7,650, 0.2.1 1,842).

`chorus.cpp` and `crowd.cpp` hold 119 lines that are the same. Making one listener of the two is still to be done (open.md).

## Time it takes

| one hop | this PC | Galaxy S24 Ultra |
|---|---|---|
| Mono | 1.1 to 1.6 ms | not measured |
| Poly, preset | 1.1 to 3.2 ms | not measured |
| Poly, Chromatic | 1.1 to 2.6 ms | 4 to 7 ms on average, at a low clock |

0.3.1-dev1 takes longer in Chromatic. On this PC, 0.3.0 and it: real guitar 2.7 and 3.2 ms a hop, `sessions` 2.0 and 2.5, `new_plays` 1.7 and 2.5, `bells` 0.9 and 1.5; with twelve stiff strings at once about 1.5 times as long. **Not measured on a phone yet.**

A hop has 23.8 ms. With 0.3.0's engine on a tablet (Xiaomi 25099RP13G, 2026-12-28) Poly in Chromatic took 2.4 ms a hop with up to eight tones, 99 of 100 hops under 7.0, the slowest 10.2, and gave the same numbers as on the PC in all of 6,713 hops.

## Settings that do nothing

`InputProfile` and `ResponseMode` are read from saved settings and used by neither mode. They are left over from the old engine.

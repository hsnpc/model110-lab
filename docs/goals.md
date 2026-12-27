# Goals, and how to change the engine

These are the owner's instructions. Where any other text in this repository disagrees, this one is right. Read it again when you begin a piece of work and when you end it. Sections 1 to 3 are a translation of what the owner wrote in Korean.

## 1. How to look at sound

Nature does not know note names. That A4 is 440 Hz is only a rule people made.

- Even when the user speaks in note names, think in frequencies (Hz).
- Treat every pitch alike, whether it fits equal temperament at 440 Hz or lies anywhere in between. A note name is something that is put on when a pitch is shown on the screen.
- Do not assume that an instrument is in tune. The truth is found by measuring the actual sound.
- How to check: the same sound must be measured at the same frequency when the A4 reference is changed.

## 2. What recognition has to achieve

**Must hold**

1. Phantoms and misses as few as possible. The goal is to have almost none.
   - Phantom: an instrument sounds and another note than the played one is shown.
   - Miss: a note was played and is not shown.
   - Noise that is picked up while nobody plays is no phantom. But if a note is played and the note of the noise still stands there, it is one.
2. Tuning has to respond well, while a note is held and while it decays.
3. The valley of a beat must not be taken for tuning. (Valley of a beat: when a sound swells and fades in turn, the moment when it is faint.)

**Should hold**

4. A note that is held and not being tuned should be shown steadily. It is not good if it wavers although nobody is tuning.

**Only if it costs nothing**

5. Blocking noise. It is nice to have, but if it harms the detection of notes, noise may get through. This holds above all in the standard mode.

These goals pull against each other. A quicker response (2) is more easily fooled by beats (3) and wavers more (4). Blocking noise hard (5) brings more misses (1). When you improve one, measure the others too and make sure that none has become worse.

## 3. How to change things

An earlier AI tried to meet these goals one by one, lost sight of the whole and kept piling up exceptions. From v0.0.8 to dev18 the number of conditions grew from 1,539 to 2,270, and of 3,247 recordings it caught 3,064 instead of 3,050. Do not go down that road again.

- Before you mend something, consider first whether the logic above it has to change. If there are several symptoms, look first whether they have one cause.
- Be wary of closing a hole with one more exception.
- Do not change anything because of a single case.
- The test is not "is the result the same as in the last version" but "does it name what really sounded".
- Report how much was gained together with how much code was added. If the gain is small, leave it out.

## 4. What Poly has to become

The final goal is all four of these, without being told anything beforehand:

- whatever tones sound together
- tones of any temperament, or of none
- any amount of detuning
- any instrument

Choosing an instrument (a preset, up to 8 strings) may make it more accurate. That comes on top of the free mode, it does not replace it.

What follows from that:

- **A guitar strum is only a very special case of Poly.** Up to eight tones, any combination is possible: all eight strings may have the same note, or all may be octaves.
- **False tones and missed tones are equally bad.** The score simply adds them up.
- **Precision may be given up.** Better a value in cents that is a little less exact than a wrong tone or a missed one. When the pitch cannot be known, say so.

## 5. What "better" means here

- Two versions hear the same sounds, and both are compared with what really sounded.
- If only one set improves, nothing has been proved. Look at all sets together.
- Values that were chosen by looking at results have to be measured again on sound that was not used for choosing. A sealed test set is sealed only until it has been opened once.
- If a difference is small, find out whether it is chance: draw the clips again, or play the same sound slightly changed.

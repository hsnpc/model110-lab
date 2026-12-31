# Instrument Tuner 110: guide for working on the engine

Read this first, whichever AI you are. It holds for all alike.

The app lives in another repository, [hsnpc/model110](https://github.com/hsnpc/model110). This one holds everything needed to **test, teach and improve its sound engine**. It compiles the engine from the app's own sources and runs it on a computer, so neither a phone nor an emulator is needed.

## What to read

| Text | When |
|---|---|
| [docs/goals.md](docs/goals.md) | **Always.** The owner's goals and rules for changing things. They stand above every other text |
| [docs/start.md](docs/start.md) | the first time on this computer |
| [docs/engine.md](docs/engine.md) | before you touch the engine |
| [docs/open.md](docs/open.md) | to choose what to work on: known faults, with figures |
| [docs/tried.md](docs/tried.md) | before you settle on a remedy: much has been tried and dropped |
| [docs/mono-tests.md](docs/mono-tests.md), [docs/poly-tests.md](docs/poly-tests.md) | to read the results |
| [docs/teach.md](docs/teach.md) | before you change learned numbers (`*_weights.inc`) |
| [docs/app.md](docs/app.md) | before you change, build or release the app |

## Rules

1. **Think in frequencies.** Note names are put on when a pitch is shown. Inside the engine nothing may be decided by note names or by A4. A pitch that fits 440 Hz equal temperament and one anywhere in between are treated alike.
2. **As few phantoms and misses as possible.** Both are equally bad. Response, beats and steadiness are kept beside that; goals.md gives the order.
3. **Do not pile up exceptions.** With several symptoms, look for one cause. Ask first whether the logic above has to change. 731 extra conditions once brought 14 of 3,247 notes.
4. **Do not say that something is better before you have measured it.** Same sounds before and after, and all the other sets as well. Say plainly what became worse, what you did not measure and what you did not try.
5. **Report the amount of code together with the gain.** If the gain is small, leave the change out.
6. **The truth comes from the sound.** Never take an engine's answer for the truth, and never assume that an instrument is in tune.

Privacy and permission:

- Recordings in `../audio/mine`, or wherever `private` in `lab.toml` points, belong to the owner. **Never upload them anywhere**, never put them into this repository, never send them to a service. `.gitignore` keeps sound files out, but do not rely on that alone.
- Before any download, say what, from where and how large, and wait for a yes.
- Commit and push only when the owner asks for it. Never force a push and never rewrite history.
- Do not touch a phone that is connected to the computer without permission. Do not open folders with signing keys.

## How to change the engine

1. **See in figures what is wrong.** The results of the current app are in `baseline/`. Then go down to the single sounds in which it fails: `python -m lab.mono clips check native` lists them, and with the name of a clip added it shows what stood there over time (`lab.poly clips` does the same).
2. **Find the cause.** Look into tried.md whether the idea has been tried.
3. **Work on a copy.** Copy `../model110/app/src/main/cpp` to another folder, change it there, and add `--app <that folder>` to every command that plays or teaches.
4. **Quick check:** `python -m lab.quick --app <folder>`, a minute.
5. **All tests**, see below. After a change to Mono test Poly as well, and the other way round: both use `dsp/` and `mono/yardstick.*`.
6. **Report:** what is better, what is worse, what stayed, how many lines more or fewer, and which values you chose by looking at these very results.
7. When the owner agrees, bring it into the app (app.md). Afterwards make the new results the baseline with `keep`, and bring open.md and tried.md up to date.

## Commands

Run them in the folder of this repository. Without arguments each one explains itself, except `lab.quick`, which simply runs.

| Command | What it does | Time on a PC with 4 cores |
|---|---|---|
| `python -m lab.quick` | basic check, no recordings needed | 1 min |
| `python -m lab.recordings fetch` / `check` / `clips` | get the public recordings / check them / cut them into 3,247 notes | 4.8 GB / 1 min / 1 min |
| `python -m lab.mono make` | makes the test sounds for Mono | 5 min |
| `python -m lab.mono check` | plays the current app and compares it with the baseline | 8 min |
| `python -m lab.poly sources`, then `make` | makes the test sounds for Poly | 10 min |
| `python -m lab.poly check` | plays the current app and compares it with the baseline | 9 min |
| `python -m lab.mono play <name> --app <folder>`, then `score baseline <name>` | plays another version, shows both side by side | 8 min |
| `python -m lab.mono clips <name> <set> [<clip>]` | the clips in which most goes wrong; one clip over time | seconds |
| `python -m lab.poly.sittings make`, `play <name> --app <folder>`, `score baseline-tag <name>` | one engine that listens on for minutes: after every change to Chromatic | 10 min, 12 min |
| `python -m lab.teach ...` | teaches the learned numbers again | see teach.md |

`check` lists what is worse than the baseline and then ends with code 1. **Being equal to the baseline is not the goal.** An engine that names more of what really sounded has to give other figures. But you must be able to say what changed, and why.

## Where things stand

- The baseline is app version **0.3.1** (versionCode 25, `680d6b5` on develop, on the test track since 2026-12-31). The one before was 0.3.0 (versionCode 24, `6c8949e`); its figures are in the history of `baseline/`.
- Mono was rebuilt for 0.1.2. 0.2.0 to 0.3.0 did not change how it hears, 0.3.1 did.
- Poly has one listener, `Crowd`, since the test build 0.3.1-dev4; with a preset it is told where the strings may lie. Up to 0.3.1-dev3, so in 0.3.0 as well, presets had one of their own, `Chorus`.
- What came into 0.3.1, build by build, 2026-12-29 to 31: **0.3.1-dev1** has another ear in Chromatic (`poly/reader`); **0.3.1-dev2** also takes away the gain that moved in front of the engine, which every mode hears (tried.md, the last two parts on Poly and "the gain in front of the engine stands still"). **0.3.1-dev3** has the code of dev2 and an ear for Chromatic that was taught anew behind the still gain (tried.md, "the ear of Chromatic taught anew behind the still gain"). **0.3.1-dev4** has one listener for all of Poly and 500 lines less (tried.md, "one listener instead of two"). **0.3.1-dev5** lets go of a stopped note in Mono after 0.3 instead of 0.8 s (tried.md, "a note that has ended goes"); its Poly is that of dev4. **0.3.1** itself does so for short notes and damped chords too, and what still sounds then comes back (tried.md, "short notes and damped chords go as well"); again only Mono is different. The documents describe 0.3.1 and say what 0.3.0 does differently. The five test builds and the release are on the app's develop on GitHub (`45e756b`, `219b88c`, `9574af7`, `771dd94`, `a6c05f5`, `680d6b5`). The release has the engine of its last test build, 0.3.1-dev6, to the letter and stands in its place; where older notes say dev6, 0.3.1 is meant. (On 2026-12-30 the owner had the dev versions put into develop between the releases; commits from 0.2.1 on have other names since then, and those from 0.3.1-dev3 on once more since 2026-12-31.)
- **Next:** strings on harmonics of lower ones (open.md P7), which need new passages for the ear; or C20 and C21 (the second stage), which now serve presets as well; or M7, M10 and M11 for Mono. Before anything is chosen: new sealed sets, those of 2026-12-30 (`s10*`, `s11*`) are open.

## Talking to the owner

The owner writes short messages in Korean. Answer in polite Korean, the conclusion first, in plain words: explain what a thing does instead of using names from the code. Before long work say how long it will take. Texts for AIs, like this one, are kept in English.

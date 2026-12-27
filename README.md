# model110-lab

Tests, teaching tools and notes for the sound engine of [Instrument Tuner 110](https://github.com/hsnpc/model110).

It compiles the engine from the app's own sources and lets it listen to thousands of recorded and made sounds on a computer, many times faster than real time. No phone, no emulator.

- **AIs start with [AGENTS.md](AGENTS.md).**
- People start with [docs/start.md](docs/start.md); then `python -m lab.quick` tells within a minute whether everything works.

| | |
|---|---|
| `lab/engine.py`, `lab/cpp` | the engine as a function that Python calls |
| `lab/mono`, `lab/poly` | test sounds, scoring, comparison with the baseline |
| `lab/teach` | teaches the numbers the engine has learned |
| `lab/recordings` | the public recordings: where they come from, how to get them |
| `baseline` | the figures of the current app |
| `docs` | goals, how the engine works, what is open, what was tried |

There is no sound in this repository. The recordings are public and are fetched from their publishers; whose they are stands in [lab/recordings/CREDITS.md](lab/recordings/CREDITS.md).

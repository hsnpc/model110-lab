# Getting started

## 1. Folders

Everything lies beside the app's repository. If something lies elsewhere, copy `lab.example.toml` to `lab.toml` and change it there (or set `LAB_APP`, `LAB_AUDIO`, `LAB_DATA`, `LAB_POLY`, `LAB_PRIVATE`, `LAB_NDK`, `LAB_CXX`, `LAB_JOBS` in the environment).

```
somewhere/
  model110/        the app; the engine is read from here
  model110-lab/    this repository
  audio/           recordings and results, outside of git
    src/           the public originals (4.8 GB)
    derived/       the 3,247 notes cut from them (0.2 GB)
    lab/           test sounds, builds, results (about 5 GB, more when teaching)
    mine/          the owner's recordings, only on the owner's computer
```

## 2. What you need

- Python 3.11 or later, `pip install -r requirements.txt`
- Something that compiles the engine:
  - **Windows:** the Android NDK that the app is built with, no other compiler. It is found by itself in the usual SDK folders (`ANDROID_HOME`, `D:/Android/Sdk`, `%LOCALAPPDATA%/Android/Sdk`). If not, write `ndk = "..."` into `lab.toml`.
  - **Linux, macOS:** `c++`, that is GCC or Clang. This form compiles without a warning (Clang 19, x86-64), but nobody has run it on such a system yet. Begin with `lab.quick` and compare one small set with the baseline.

On Windows the NDK makes machine code that Python lays into memory and calls. It is the same compiler and the same math library as in the app on the phone, and its results were equal to those of the Android emulator to the last digit (546 clips compared), many times faster. When the app's sources change, the engine is built anew by itself.

## 3. A check without recordings

```
python -m lab.quick
```

It takes about a minute and every line has to say `ok`. Up to here nothing needs to be downloaded.

## 4. The recordings

Ask the owner before downloading. On the owner's computer everything is there already.

```
python -m lab.recordings check      # is everything there and undamaged?
python -m lab.recordings fetch      # gets only what is missing, 4.8 GB in all
python -m lab.recordings clips      # cuts the 3,247 notes
```

Real guitar playing is used for testing Poly only and is fetched separately (about 0.85 GB).

```
python -m lab.poly.strums.build fetch
python -m lab.poly.strums.build     # makes sound and truth, about 12 minutes
```

Whose recordings these are and under which terms: [lab/recordings/CREDITS.md](../lab/recordings/CREDITS.md).

## 5. Making the test sounds, and measuring

```
python -m lab.mono make             # 5 min, 2.7 GB
python -m lab.mono check
python -m lab.poly sources open     # 1 min, 0.6 GB (teach: only for teaching)
python -m lab.poly make             # 6 min, 1.2 GB
python -m lab.poly check
```

The same seeds give the same sounds everywhere. How to read the results: [mono-tests.md](mono-tests.md), [poly-tests.md](poly-tests.md).

## 6. Calling the engine from Python

```python
import numpy as np
from lab.engine import Engine
e = Engine()                                          # or Engine("another/cpp/folder")
t = np.arange(96000) / 48000
x = 0.1 * np.sin(2 * np.pi * 123.4 * t)
for heard, centre, level, tones in e.play(x, 48000):  # mode='poly', targets=[...], a4=..., strong=1
    print(heard, tones)                               # (state, Hz, target Hz, place)
```

## If something goes wrong

- **"No room in memory for the engine"**: on Windows a process can hold only one engine. Use `play_all` for more. A script of your own that uses it needs `if __name__ == '__main__':` and has to be a file, not text piped into Python.
- **`ValueError: the engine would refuse this`**: a setting outside the engine's range (hertz, sample rate, number of strings).
- **The engine dies without a word**: a fault in the engine takes the Python process along. `lab.quick` runs it in a process of its own and says so.
- **"... has changed where teaching looks in"**: the app's Poly code has changed and `lab/teach/hooks.py` no longer finds its places. Adapt it to the new lines.
- numpy gets very slow beside other work: set `OPENBLAS_NUM_THREADS=1`.

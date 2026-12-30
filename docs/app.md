# The app's repository

[hsnpc/model110](https://github.com/hsnpc/model110): Android, screens in Java 17, engine in C++17, no Kotlin, no web view (gone since 0.2.0).

## Where things are

| Place in `app/src/main` | What |
|---|---|
| `cpp/` | the engine, see [engine.md](engine.md). `core_sources.cmake` lists its files; a new `.cpp` has to be added there, and the lab finds it by itself |
| `cpp/android_jni_bridge.cpp` | microphone (Oboe), the factor in front of the engine, and the row of numbers that goes to Java for every frame |
| `cpp/realtime_tuner.cpp` | the queue between the threads of the phone |
| `java/.../Frame.java` | reads that row of numbers. If you add a value to a frame, change both ends |
| `java/.../Tuner.java`, `BasicScreen`, `Stage`, `Place` | Basic: logic, screen, drawing, layout. A note leaves the screen of Mono 150 ms after its last report (`LATE`, for reports that come late; up to 0.3.1-dev4 360 ms, above 1150 Hz 950). The twelve notes and their octave (Chromatic) stand in `Tuner` and serve both screens |
| `assets/art/` | the drawings of the instruments in Basic, and since 0.3.0 the small keyboard of Chromatic; the names of their groups are what the code looks for (`Art.java`) |
| `java/.../ProTuner.java`, `ProScreen`, `ProPages`, `ProPlace`, `Meter`, `Strings` | Pro |
| `java/.../Tones.java` | Poly in Chromatic: which tone keeps which place on the screen |
| `assets/pro.txt` | the instruments and tunings of Pro |
| `res/values`, `res/values-ko` | all texts. The app will be translated into about 72 languages: no text in the code |

## Building

- Android Studio, or `gradlew assembleDebug` / `bundleRelease`. NDK 28.2, CMake 3.22.1, compileSdk 36, minSdk 26, Oboe 1.9.3.
- The engine is compiled with `-O3 -fno-math-errno`, the lab uses `-O2 -fno-math-errno`. The compiler of a phone build also joins multiplications and additions into one step. Neither changed any result so far beyond the last digits.
- A release build is shrunk by R8. Try the shrunk build, not only the debug build, before it is given to the owner.
- The owner signs and uploads. Never ask for the signing key or its password, and do not open the folder it lies in.

## Bringing a new engine in

1. Copy the changed files from your copy into `app/src/main/cpp`, nothing else.
2. `python -m lab.quick`, `python -m lab.mono check`, `python -m lab.poly check`, now without `--app`: they must give what your copy gave.
3. Build the app and look at it on an emulator: Mono and Poly, a preset, Chromatic, muting, changing between them.
4. Show the owner the figures. When it is accepted: `python -m lab.mono keep check`, `python -m lab.poly keep check`, and bring [open.md](open.md) and [tried.md](tried.md) up to date.

## Versions

- **The number follows what users notice.** Something they can newly do, or a clearly different experience, raises the middle number (0.4.0). Better accuracy, polish and repairs raise the last one (0.3.1). Say which number you would take and why **before** you set it; the owner decides.
- `versionCode` rises only with a release. 0.3.0 has 24, the next release 25. Development builds keep the code of the last release.
- Development versions are called 0.3.1-dev1, -dev2 and so on. The count begins again after each release. Changes to screens alone keep the number.
- The version history inside the app (`res/values*/strings.xml`) gets a few short lines in Korean and English, in the words of a user, not of a programmer.
- Release notes for the Play Store: Korean and English, short.

## Branches

- Work happens on a branch from `develop`. `develop` holds one commit for each version.
- `main` holds releases only. It is written **after** the owner says that the build has been uploaded, and only when asked.
- `main` and `develop` have no common ancestor, for historical reasons. The owner will join them by hand. Until then a release on `main` is one new commit with exactly the files of the release commit on `develop` (`git commit-tree`). Look first: `git merge-base main develop`. If it finds something, they have been joined and `git merge --ff-only develop` does it.
- **No force push, no rewriting of history, no deleting of branches.** Do not propose it either.
- Commits carry the signature of the AI that helped. Do not remove existing ones.

## Phones

- A phone that is connected to the computer may be in use by somebody else. Name the device in every `adb` command, never use plain `adb`, `adb kill-server` or `installDebug`, and install something on the owner's phone only after a yes for that very installation.
- An emulator hears nothing useful. Listening is tested with this repository, screens on the emulator, and how it feels by the owner on a real phone.

## Decided by the owner, not to be changed in passing

- Colours: system, light and dark only. Blue, orange and green mean low, high and in tune, nothing else. Violet: a string held by hand. Magenta: a string moved up to another note, teal: moved down (since 0.3.0).
- Sharp and flat signs are as tall as the letters, for people who do not see well.
- One mark on a scale stands for one value that can be set.
- Only one font is bundled (Jost). Few licences.
- Landscape: the instrument stands upright, the tuner is at the left, and the keys stay in the same place whatever the instrument.
- Words in the app: "크로매틱", "Mono 전용", "직접 구성", "악기 프리셋", "Poly" (never "Beta" or a name of its own).
- Basic is for beginners and opens first. Pro is for everybody else.
- Basic Chromatic (since 0.3.0): a small keyboard stands in the place of the instrument, joined by a cord, not by the clip. A key holds its note. In octave 8 only C8 can be chosen. In Poly every tone that sounds gets a ball with the number of its octave on its key.
- Every page that slides up starts small, can be drawn out, and remembers the size the user gave it. The keys for changing and setting back a note stand together.

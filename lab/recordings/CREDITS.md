# Whose recordings these are

This repository contains no sound. `python -m lab.recordings fetch` gets the recordings below from where they were published. `originals.csv` says which part of which file is used, `catalog.csv` describes the 3,247 notes cut from them.

| Folder | What | By | Terms |
|---|---|---|---|
| `iowa`, `iowaplus` | piano (Steinway B), strings, winds, guitar, marimba and others, 308 files | Lawrence Fritts, University of Iowa Electronic Music Studios, [Musical Instrument Samples](https://theremin.music.uiowa.edu/mis.html) | free for any project without restrictions, as the publisher states |
| `kw` | upright piano (Kawai), 66 files | Gonzalo, Roberto; [FreePats Upright Piano KW](https://github.com/freepats/upright-piano-KW) | CC0 1.0 |
| `plucks` | classical and electric guitar, bass, ukulele, accordion, bagpipe, ocarina, hang, water glasses, 354 files | Roberto, Gonzalo, Andrea Biasior, Mateusz Dąbrowski, Gilles Sadowski, Jeff Stauffer, michael02022, Piotr Barz, Xavimart, Mar; [FreePats](https://github.com/freepats) | CC0 1.0 |
| `meta` | upright piano with felt, 352 files | [Meta Open Sound, Meta Piano v1.0.0](https://github.com/facebookincubator/Meta-open-sound/releases/tag/meta-piano-v1.0.0) | CC0 1.0 |
| `vsco2` | 20 orchestral instruments, 1,183 files | Sam Gossner, Simon Dalzell, edited by Elan Hickler; [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) | CC0 1.0 |
| `vcsl` | recorders, organs, harmonicas, saxophones, đàn tranh, harpsichord, kalimba, mbira, balafon and others, 357 files | Versilian Studios and contributors, pipe organ by Simon Dalzell of Ivy Audio; [VCSL](https://github.com/sgossner/VCSL) | CC0 1.0 |
| `guitarset` | 60 accompaniments on an acoustic guitar, by microphone and by a pickup for every string (`lab/poly/strums`) | Qingyang Xi, Rachel Bittner, Johan Pauwels, Xuzhou Ye, Juan Pablo Bello; [GuitarSet, Zenodo 3371780](https://zenodo.org/records/3371780) | CC BY 4.0 |
| `guitartechs` | 16 recordings of chords on electric guitars (`lab/poly/strums`) | the authors of Guitar-TECHS; [Zenodo 14963133](https://zenodo.org/records/14963133) | CC BY 4.0 |

Whoever passes on sound from the last two sets, or anything made of it, has to name its authors. This repository passes on no sound, only the way to get it.

The learned numbers in the app (`yardstick_weights.inc`, `reader_weights.inc`, `crowd_weights.inc`; up to 0.3.1-dev3 also `ear_weights.inc`, `chorus_weights.inc`) were taught with the recordings above, except `guitarset` and `guitartechs`, and with sounds made by computer. Those two sets are used for testing only; keep it that way. When Poly was taught, noise recorded in the owner's room (no instrument) was among the backgrounds. It is not here; this repository puts made noise in its place.

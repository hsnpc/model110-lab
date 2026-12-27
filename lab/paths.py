"""Where things lie. Everything can be set in lab.toml beside this folder (see lab.example.toml) or in the environment
(LAB_APP, LAB_AUDIO, LAB_DATA, LAB_PRIVATE, LAB_NDK, LAB_CXX, LAB_JOBS); without either, the usual places beside this repository are taken."""
import os, sys, tomllib
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
_f = HOME / 'lab.toml'
_set = tomllib.loads(_f.read_text(encoding='utf-8')) if _f.exists() else {}


def _get(name, usual):
    return os.environ.get('LAB_' + name.upper()) or _set.get(name) or usual


def _path(name, usual):
    p = Path(_get(name, usual)).expanduser()
    return p if p.is_absolute() else (HOME / p).resolve()


APP = _path('app', '../model110')                   # the app's repository
CPP = APP / 'app/src/main/cpp'                      # its engine
AUDIO = _path('audio', '../audio')                  # recordings, outside of git
SRC = AUDIO / 'src'                                 # public originals, as lab.recordings lays them down
DERIVED = AUDIO / 'derived'                         # what is made of them: the 3,247 notes in clips/
PRIVATE = _path('private', '../audio/mine')         # the owner's own recordings; only on the owner's computer
DATA = _path('data', '../audio/lab')                # test sets, builds and results of this repository
POLY = _path('poly', '../audio/derived/poly2')      # passages for free Poly (large)
NDK = _get('ndk', '')                               # only on Windows without a compiler; found by itself in the Android SDK
CXX = _get('cxx', '')                               # another compiler than c++
JOBS = int(_get('jobs', max(1, min(8, (os.cpu_count() or 2) - 1))))


def need(p, what):
    """p, or a plain word about what is missing"""
    if not Path(p).exists():
        sys.exit(f'{what} is missing: {p}\nSee docs/start.md; places are set in lab.toml.')
    return Path(p)

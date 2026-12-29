"""Teaching passages through the engine that writes down what it asks (hooks.py): one file of rows for each set and stage."""
import json, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from .. import engine, paths
from ..poly.run import jobs_of, where
from . import hooks
from .learn import ROWS, sizes

ROOM = 192 << 20
_E = _R = None


def _start(path):
    global _E, _R
    _E, _R = engine.Engine(path=path), [np.zeros(ROOM, np.uint8) for _ in range(2)]


def _one(job):
    file, offset, count, rate, how, clip, every = job
    a = _E.a
    a.rows[0], a.rows[1], a.rowsRoom, a.clip, a.every = _R[0].ctypes.data, _R[1].ctypes.data, ROOM, clip, every
    a.rowsCount[0] = a.rowsCount[1] = 0
    _E.raw(np.fromfile(file, '<f4', count, offset=4 * offset), rate, **how)
    return [_R[i][:a.rowsCount[i]].tobytes() for i in range(2)]


def play(round, kind, names, every=10, cpp=None):
    """kind: free: Chromatic, or preset: told the strings of the passage (chords that change are left out, no preset fits them)
    every: of so many looks one is written down (three times as often right after a stroke)"""
    path = engine.build(hooks.source(cpp), flags=('-DLAB_TEACH',))
    (ROWS / round).mkdir(parents=True, exist_ok=True)
    json.dump(sizes(cpp=cpp or paths.CPP), open(ROWS / round / 'sizes.json', 'w'))
    with ProcessPoolExecutor(paths.JOBS, initializer=_start, initargs=(path,)) as ex:
        for name in names:
            home, t0 = paths.need(where(name) or paths.DATA / 'poly/sets' / f'{name}.npz', 'The passages (python -m lab.poly make ' + name + ')'), time.time()
            J = json.load(open(home / f'{name}.json'))
            todo = [(str(home / f'{name}.f32'), off, n, rate, dict(mode='poly', strong=strong, gain=engine.GAIN * mic, targets=t if kind == 'preset' else []), i, every)
                    for i, (_, strong, mic, rate, off, n, t) in enumerate(jobs_of(home, name)) if kind == 'free' or J[i]['kind'] != 'play']
            with open(ROWS / round / f'{name}.0', 'wb') as a, open(ROWS / round / f'{name}.1', 'wb') as b:
                for r in ex.map(_one, todo):
                    a.write(r[0])
                    b.write(r[1])
            print(f'{round}/{name}: {len(todo)} clips, {(ROWS / round / f"{name}.0").stat().st_size / 1e6:.0f} MB of questions, {(ROWS / round / f"{name}.1").stat().st_size / 1e6:.0f} MB of tones, {time.time() - t0:.0f} s', flush=True)

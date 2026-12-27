"""Real strums with measured truth: gsdev and gsseal (GuitarSet, 60 accompaniments on an acoustic guitar) and techseal (Guitar-TECHS, 16 recordings of chords).

    python -m lab.poly.strums.build fetch      downloads what is needed from Zenodo (about 0.85 GB; both sets CC BY 4.0) to SRC/guitarset, SRC/guitartechs
    python -m lab.poly.strums.build            sound and truth into POLY (12 minutes on four cores; what is done is not done again)

How the truth was measured and how good it is: docs/poly-strums.md. No engine is asked for it."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from ... import paths

HERE = Path(__file__).resolve().parent
GS, TECHS, WORK = paths.SRC / 'guitarset', paths.SRC / 'guitartechs', paths.DATA / 'poly/strums'
# GuitarSet: Zenodo record 3371780. Guitar-TECHS: 14963133.
PARTS = [('3371780', 'annotation.zip', GS / 'jams', 'jams.want'), ('3371780', 'audio_mono-mic.zip', GS / 'mic', 'mic.want'), ('3371780', 'audio_hex-pickup_debleeded.zip', GS / 'hex', 'hex.want'),
         ('14963133', 'P1_chords.zip', TECHS / 'P1', 'P1.want'), ('14963133', 'P2_chords.zip', TECHS / 'P2', 'P2.want')]


def run(script, *a, **env):
    e = dict(os.environ, OPENBLAS_NUM_THREADS='1', STRUMS_OUT=str(paths.POLY), STRUMS_SRC=str(paths.SRC), PYTHONDONTWRITEBYTECODE='1', **env)
    subprocess.run([sys.executable, str(HERE / script), *map(str, a)], check=True, env=e)


def main(a):
    if a and a != ['fetch']:
        print(__doc__)
        return
    if a:
        for record, file, out, want in PARTS:
            run('fetch_part.py', 'get', file, out, HERE / 'lists' / want, RECORD=record)
        return
    paths.need(GS / 'mic', 'GuitarSet (python -m lab.poly.strums.build fetch)')
    paths.POLY.mkdir(parents=True, exist_ok=True)
    run('prep.py', GS, WORK)
    n = max(1, paths.JOBS)
    left = [f'{p.parent.name}/{p.stem[4:]}' for p in sorted(TECHS.glob('P*/exo_*.mp3')) if not (WORK / 'techs' / f'{p.parent.name}_{p.stem[4:]}.npz').exists()]
    with ThreadPoolExecutor(n) as ex:
        list(ex.map(lambda i: run('gs.py', WORK, WORK / 'gs', '-p', '012345', f'{i}/{n}'), range(n)))
        list(ex.map(lambda i: left[i::n] and run('techs.py', TECHS, WORK / 'techs', *left[i::n]), range(n)))
    for name, src, kind, *who in (('gsdev', 'gs', 'gs', '012'), ('gsseal', 'gs', 'gs', '345'), ('techseal', 'techs', 'tech')):
        run('pack.py', WORK / src, paths.POLY, name, kind, *who)
        if kind == 'gs':        # tones whose own string channel contradicts them; the other set has no such channels
            run('repair_found.py', name, '-write')
    run('verify.py', paths.POLY, 'gsdev', 'gsseal', 'techseal')


if __name__ == '__main__':
    main(sys.argv[1:])

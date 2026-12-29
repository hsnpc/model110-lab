import argparse
from pathlib import Path
from . import learn


def _share(x):
    """0.4 or 1/3"""
    a, _, b = x.partition('/')
    return float(a) / float(b or 1)


def main():
    p = argparse.ArgumentParser(prog='python -m lab.teach', description=learn.__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('what', nargs='*')
    p.add_argument('--epochs', type=int)
    p.add_argument('--hidden')
    p.add_argument('--from', dest='start')
    p.add_argument('--rate', type=float)
    p.add_argument('--chords', type=float, default=1.0)
    p.add_argument('--every', type=int, default=10)
    p.add_argument('--per', type=int, default=14)
    p.add_argument('--stopped', type=float)
    p.add_argument('--picked', type=float, default=1.0)
    p.add_argument('--soft', type=float, default=0.8)
    p.add_argument('--unheard', type=float)
    p.add_argument('--no', type=float, default=1.65)
    p.add_argument('--mix', default='plain', choices=('plain', 'root', 'thin'))
    p.add_argument('--seed', type=int)
    p.add_argument('--app')
    a = p.parse_args()
    w = a.what or ['']
    cpp = None if not a.app else Path(a.app) / 'app/src/main/cpp' if (Path(a.app) / 'app').exists() else Path(a.app)
    if w[0] == 'play' and len(w) == 4 and w[2] in ('free', 'preset'):
        from . import play
        play.play(w[1], w[2], w[3].split(','), a.every, cpp)
    elif w[0] in ('ear', 'later') and len(w) == 3:
        learn.teach(w[0], w[1].split(','), Path(w[2]), a.epochs, a.hidden and [int(x) for x in a.hidden.split(',')], a.start, a.rate, cpp, a.chords, a.stopped or 1, a.picked, a.seed or 1, unheard=1 if a.unheard is None else a.unheard, mix=a.mix)
    elif w[0] == 'strings' and len(w) == 3 and a.start:
        learn.strings(w[1].split(','), Path(w[2]), a.start, a.epochs or 6, a.rate or 2e-3, a.stopped or 3, a.picked, 1 if a.unheard is None else a.unheard, a.no, a.seed or 1)
    elif w[0] == 'pupil' and len(w) == 5 and w[1] in ('ear', 'later'):
        learn.teach(w[1], w[2].split(','), Path(w[4]), a.epochs or 8, [int(x) for x in (a.hidden or '96,48').split(',')], a.start, a.rate, cpp, a.chords, a.stopped or 1, a.picked, a.seed or 1, w[3], a.soft, 1 if a.unheard is None else a.unheard, a.mix)
    elif w[0] == 'shift' and len(w) == 4:
        learn.shift(w[1], float(w[2]), Path(w[3]))
    elif w[0] == 'join' and len(w) == 5:
        learn.join(w[1], w[2], _share(w[3]), Path(w[4]))
    elif w[0] == 'judge' and len(w) == 4 and w[1] in ('ear', 'later'):
        learn.judge(w[1], w[2], w[3].split(','))
    elif w[0] == 'mono':
        from . import mono
        a.seed = a.seed or 101
        mono.main(w[1:], a, cpp)
    else:
        p.print_help()


if __name__ == '__main__':
    main()

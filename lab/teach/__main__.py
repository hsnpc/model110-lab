import argparse
from pathlib import Path
from . import learn


def main():
    p = argparse.ArgumentParser(prog='python -m lab.teach', description=learn.__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('what', nargs='*')
    p.add_argument('--epochs', type=int)
    p.add_argument('--hidden')
    p.add_argument('--from', dest='start')
    p.add_argument('--rate', type=float)
    p.add_argument('--every', type=int, default=10)
    p.add_argument('--per', type=int, default=14)
    p.add_argument('--seed', type=int, default=101)
    p.add_argument('--app')
    a = p.parse_args()
    w = a.what or ['']
    cpp = None if not a.app else Path(a.app) / 'app/src/main/cpp' if (Path(a.app) / 'app').exists() else Path(a.app)
    if w[0] == 'play' and len(w) == 4 and w[2] in ('free', 'preset'):
        from . import play
        play.play(w[1], w[2], w[3].split(','), a.every, cpp)
    elif w[0] in ('free', 'preset') and len(w) == 4 and w[1] in ('ear', 'later'):
        learn.teach(w[0], w[1], w[2].split(','), Path(w[3]), a.epochs, a.hidden and [int(x) for x in a.hidden.split(',')], a.start, a.rate, cpp)
    elif w[0] == 'judge' and len(w) == 5:
        learn.judge(w[1], w[2], w[3], w[4].split(','))
    elif w[0] == 'mono':
        from . import mono
        mono.main(w[1:], a, cpp)
    else:
        p.print_help()


if __name__ == '__main__':
    main()

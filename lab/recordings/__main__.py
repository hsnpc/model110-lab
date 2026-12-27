"""python -m lab.recordings fetch|check|clips, see __init__.py"""
import sys
from . import main
if __name__ == '__main__':
    main(sys.argv[1:])

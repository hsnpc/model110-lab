"""python -m lab.poly sources|make|play|score|check|keep ... , see docs/poly-tests.md"""
import sys
from . import run
if __name__ == '__main__':
    run.main(sys.argv[1:])

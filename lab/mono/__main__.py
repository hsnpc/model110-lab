"""python -m lab.mono make|play|score ... , see docs/mono-tests.md"""
import sys
from . import run
if __name__ == "__main__":
    run.main(sys.argv[1:])

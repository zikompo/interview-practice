"""Runs a solution with common imports already in scope, like LeetCode does.

    python3 prelude.py path/to/solution.py

run.py and sandbox_harness.py launch every solution through this file, so solution.py
can use defaultdict, heapq, Decimal and the rest without importing them. Stdlib only:
it is also uploaded to the Vercel Sandbox VM. Tracebacks start at the solution's frames.
"""
import os
import runpy
import sys
import traceback

IMPORTS = """
import bisect
import heapq
import itertools
import math
import re
import string
import sys
from collections import Counter, OrderedDict, defaultdict, deque
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from functools import cache, cmp_to_key, lru_cache, reduce
from itertools import accumulate, combinations, permutations, product
from math import ceil, floor, gcd, inf, sqrt
"""


def main():
    path = os.path.abspath(sys.argv[1])
    sys.argv = [path]
    sys.path[0] = os.path.dirname(path)
    scope = {}
    exec(IMPORTS, scope)
    del scope["__builtins__"]
    try:
        runpy.run_path(path, init_globals=scope, run_name="__main__")
    except Exception as err:
        tb = err.__traceback__
        while tb and tb.tb_frame.f_code.co_filename != path:
            tb = tb.tb_next
        traceback.print_exception(type(err), err, tb)
        sys.exit(1)


if __name__ == "__main__":
    main()

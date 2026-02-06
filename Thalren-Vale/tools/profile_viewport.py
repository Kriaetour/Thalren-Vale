"""Simple profiling script for viewport generation.

Usage:
    python tools/profile_viewport.py --count 500 --seed 42

If `pyinstrument` is installed, it will be used for a lightweight report. Otherwise falls back to cProfile.
"""
import time
import argparse

try:
    from pyinstrument import Profiler
    _HAS_PYINSTRUMENT = True
except Exception:
    _HAS_PYINSTRUMENT = False

import os, sys
# Ensure repository root is on sys.path so scripts can import top-level Modules package
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from Modules.viewport_generator import generate_viewport


def run_profile(count=500, seed=None):
    def workload():
        for i in range(count):
            generate_viewport(['monster.txt', 'npc.txt', 'rock.txt', 'tree.txt'], seed=seed)

    if _HAS_PYINSTRUMENT:
        p = Profiler()
        p.start()
        start = time.time()
        workload()
        elapsed = time.time() - start
        p.stop()
        print(f"Elapsed: {elapsed:.3f}s")
        print(p.output_text(unicode=True, color=True))
    else:
        import cProfile, pstats, io
        pr = cProfile.Profile()
        pr.enable()
        start = time.time()
        workload()
        elapsed = time.time() - start
        pr.disable()
        s = io.StringIO()
        ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
        ps.print_stats(30)
        print(f"Elapsed: {elapsed:.3f}s")
        print(s.getvalue())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--count', type=int, default=500)
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    run_profile(count=args.count, seed=args.seed)

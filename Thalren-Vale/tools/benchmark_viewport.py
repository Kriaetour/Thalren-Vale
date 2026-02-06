import time, os, sys, json
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from Modules.viewport_generator import generate_viewport

def bench(count=200):
    # non-deterministic
    start = time.time()
    for _ in range(count):
        generate_viewport(['monster.txt','npc.txt','rock.txt','tree.txt'], seed=None)
    nondet_elapsed = time.time() - start
    nondet_per = nondet_elapsed / count if count else float('inf')

    # deterministic
    start = time.time()
    for _ in range(count):
        generate_viewport(['monster.txt','npc.txt','rock.txt','tree.txt'], seed=42)
    det_elapsed = time.time() - start
    det_per = det_elapsed / count if count else float('inf')

    return {
        'non_deterministic_total': nondet_elapsed,
        'non_deterministic_per_run': nondet_per,
        'deterministic_total': det_elapsed,
        'deterministic_per_run': det_per,
        'runs': count
    }

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--count', type=int, default=500, help='Number of runs per benchmark')
    parser.add_argument('--json', action='store_true', help='Emit JSON metrics')
    args = parser.parse_args()
    metrics = bench(args.count)
    if args.json:
        print(json.dumps(metrics))
    else:
        print('Benchmark: non-deterministic (no cache)')
        print(f"Elapsed: {metrics['non_deterministic_total']:.4f}s for {metrics['runs']} runs ({metrics['non_deterministic_per_run']:.6f}s per run)")
        print('\nBenchmark: deterministic (cached)')
        print(f"Elapsed: {metrics['deterministic_total']:.4f}s for {metrics['runs']} runs ({metrics['deterministic_per_run']:.6f}s per run)")
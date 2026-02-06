"""Compare benchmark metrics against stored baselines.

Usage:
  python tools/check_benchmarks.py [--update-baseline]

If --update-baseline is passed, baselines are regenerated from current measurements.
Otherwise, the script fails with non-zero exit code if any metric regresses more than the allowed threshold.
"""
import subprocess, json, os, sys, argparse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BASELINE_PATH = os.path.join(ROOT, '.benchmarks', 'baselines.json')

THRESHOLD_PERCENT = 0.25  # percent threshold (25%)
ABS_THRESHOLD_SECONDS = 1e-5  # absolute threshold for small time baselines (10 microseconds)
MIN_SIGNIFICANT_SECONDS = 1e-4  # if baseline < this, require absolute delta above ABS_THRESHOLD_SECONDS
TRIALS = 3
VIEWPORT_COUNT = 1000
SLOTS_COUNT = 1000
MIN_SIGNIFICANT_BYTES = 1024  # if baseline bytes change is smaller than this, use absolute check
ABS_BYTES_THRESHOLD = 1024  # absolute bytes threshold (1 KB)

parser = argparse.ArgumentParser()
parser.add_argument('--update-baseline', action='store_true', help='Measure and update baseline metrics')
args = parser.parse_args()

os.makedirs(os.path.dirname(BASELINE_PATH), exist_ok=True)


def run_cmd(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, shell=False, cwd=ROOT)
    return p.returncode, p.stdout.decode('utf-8')


from statistics import median

def measure():
    metrics = {'viewport': [], 'slots': []}

    # viewport: run multiple trials and take median per-field
    for _ in range(TRIALS):
        rc, out = run_cmd([sys.executable, 'tools/benchmark_viewport.py', '--count', str(VIEWPORT_COUNT), '--json'])
        if rc != 0:
            raise SystemExit('benchmark_viewport failed')
        metrics['viewport'].append(json.loads(out))

    # slots
    for _ in range(TRIALS):
        rc, out = run_cmd([sys.executable, 'tools/benchmark_slots.py', '--count', str(SLOTS_COUNT), '--json'])
        if rc != 0:
            raise SystemExit('benchmark_slots failed')
        metrics['slots'].append(json.loads(out))

    # reduce to median per metric
    reduced = {'viewport': {}, 'slots': {}}
    for key in ['non_deterministic_total','non_deterministic_per_run','deterministic_total','deterministic_per_run','runs']:
        vals = [m[key] for m in metrics['viewport']]
        reduced['viewport'][key] = median(vals)
    # slots
    for key in ['no_slots_bytes','with_slots_bytes','instances']:
        vals = [m[key] for m in metrics['slots']]
        reduced['slots'][key] = median(vals)

    return reduced


def load_baseline():
    if not os.path.exists(BASELINE_PATH):
        return None
    with open(BASELINE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_baseline(metrics):
    with open(BASELINE_PATH, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2)


if args.update_baseline:
    m = measure()
    save_baseline(m)
    print('Baseline updated at', BASELINE_PATH)
    print(json.dumps(m, indent=2))
    sys.exit(0)

baseline = load_baseline()
if baseline is None:
    print('Baseline missing; run with --update-baseline to create one')
    sys.exit(2)

current = measure()

# Compare viewport deterministic per-run times
b_v = baseline['viewport']
c_v = current['viewport']

regressions = []

# Helper for time metrics: require percent regression AND a minimum absolute delta when baseline is tiny
def _check_time_metric(name, bv, cv):
    if bv <= 0:
        return None
    delta = cv - bv
    ratio = delta / abs(bv)
    # If baseline is very small, require an absolute delta to avoid noisy false-positives
    if abs(bv) < MIN_SIGNIFICANT_SECONDS:
        if delta > ABS_THRESHOLD_SECONDS and ratio > THRESHOLD_PERCENT:
            return (name, bv, cv, ratio)
        return None
    else:
        if ratio > THRESHOLD_PERCENT:
            return (name, bv, cv, ratio)
        return None

# Deterministic and non-deterministic per-run (lower is better)
for key in ['deterministic_per_run', 'non_deterministic_per_run']:
    bv = b_v[key]
    cv = c_v[key]
    res = _check_time_metric(f'viewport.{key}', bv, cv)
    if res:
        regressions.append(res)

# slots: we want with_slots_bytes to be smaller (lower is better). Use absolute threshold for small baselines.
b_s = baseline['slots']
c_s = current['slots']
for key in ['with_slots_bytes']:
    bv = b_s[key]
    cv = c_s[key]
    delta = cv - bv
    # If baseline is very small in magnitude, require absolute change; otherwise use percent
    if abs(bv) < MIN_SIGNIFICANT_BYTES:
        if delta > ABS_BYTES_THRESHOLD:
            regressions.append((f'slots.{key}', bv, cv, delta))
    else:
        ratio = delta / abs(bv)
        if ratio > THRESHOLD_PERCENT:
            regressions.append((f'slots.{key}', bv, cv, ratio))

if regressions:
    print('Benchmark regressions detected:')
    for name, old, new, ratio in regressions:
        print(f' - {name}: baseline={old}, current={new}, regression={(ratio*100):.2f}%')
    print('\nIf this change is expected, run:')
    print('  python tools/check_benchmarks.py --update-baseline')
    sys.exit(3)

print('All benchmarks within threshold')
sys.exit(0)

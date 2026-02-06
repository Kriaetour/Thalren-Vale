import tracemalloc, argparse, json

parser = argparse.ArgumentParser()
parser.add_argument('--count', type=int, default=1000, help='Number of instances to allocate for the benchmark')
parser.add_argument('--json', action='store_true', help='Emit JSON metrics')
args = parser.parse_args()

class NoSlots:
    def __init__(self, a, b, c, d):
        self.a = a
        self.b = b
        self.c = c
        self.d = d

class WithSlots:
    __slots__ = ('a','b','c','d')
    def __init__(self, a, b, c, d):
        self.a = a
        self.b = b
        self.c = c
        self.d = d


def run(count):
    tracemalloc.start()
    before = tracemalloc.take_snapshot()
    arr = [NoSlots(i,i,i,i) for i in range(count)]
    snap1 = tracemalloc.take_snapshot()
    arr = None

    arr2 = [WithSlots(i,i,i,i) for i in range(count)]
    snap2 = tracemalloc.take_snapshot()
    arr2 = None
    ns_diff = sum(s.size_diff for s in snap1.compare_to(before, 'lineno'))
    ws_diff = sum(s.size_diff for s in snap2.compare_to(snap1, 'lineno'))
    if args.json:
        print(json.dumps({'no_slots_bytes': ns_diff, 'with_slots_bytes': ws_diff, 'instances': count}))
    else:
        print(f"NoSlots allocated diff: {ns_diff} bytes")
        print(f"WithSlots allocated diff: {ws_diff} bytes")

if __name__ == '__main__':
    run(args.count)

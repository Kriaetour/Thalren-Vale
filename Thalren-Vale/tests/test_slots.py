import tracemalloc
import unittest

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

class TestSlotsMemory(unittest.TestCase):
    def test_slots_reduce_memory(self):
        tracemalloc.start()
        before = tracemalloc.take_snapshot()
        arr = [NoSlots(i,i,i,i) for i in range(1000)]
        snap1 = tracemalloc.take_snapshot()
        arr = None
        arr2 = [WithSlots(i,i,i,i) for i in range(1000)]
        snap2 = tracemalloc.take_snapshot()
        arr2 = None
        no_slots_diff = sum(stat.size_diff for stat in snap1.compare_to(before, 'lineno'))
        slots_diff = sum(stat.size_diff for stat in snap2.compare_to(snap1, 'lineno'))
        self.assertTrue(slots_diff < no_slots_diff)

if __name__ == '__main__':
    unittest.main()

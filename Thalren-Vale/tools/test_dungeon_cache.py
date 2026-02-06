import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from Modules.dungeon_generator import DungeonGenerator

# Use a simple monster mapping that exists
mm = {'troll': lambda: None, 'giant_eagle': lambda: None, 'thalraxos': lambda: None}

dg = DungeonGenerator(mm)
print('Generating deterministic seed=42')
d2 = dg.generate(num_floors=2, rooms_per_floor=6, seed=42)
print('Regenerating deterministic seed=42 (should use cache)')
d3 = dg.generate(num_floors=2, rooms_per_floor=6, seed=42)
print('d2 == d3?', d2 == d3)
print('Cache keys:', list(dg._cache.keys()))
try:
    print('Attempting a non-deterministic generation (may fail on small knobs)')
    d1 = dg.generate(num_floors=2, rooms_per_floor=6)
    print('Non-deterministic generated successfully')
except Exception as e:
    print('Non-deterministic generation raised:', type(e), e)

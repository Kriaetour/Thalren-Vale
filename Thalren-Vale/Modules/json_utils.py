import json
from .player import Player
from .npc import NPC, Shopkeeper, QuestGiver, Banker, Guard, ProceduralQuestGiver, Innkeeper
from .item import Item, Weapon, Armor, Consumable, Spellbook, RecipeScroll, Key, Word
from .monster import Monster, Goblin, Orc, Slime, Skeleton, Zombie, DireWolf, Troll, Specter, GiantSpider, Bandit, RiverSerpent, WildBoar, AshboundCultist, FireSpirit, GiantEagle, SpectralWolf, Thalraxos, Mimic, ShadowWolf, ShadowCultist, CultFanatic, CultistBandit, BanditLeader
from .quest import Quest
from .skill import Skill
from .faction import Faction
from .ability import Ability
from .recipe import Recipe
from .resource_node import ResourceNode


class GameEncoder(json.JSONEncoder):
    """
    A custom JSON encoder for game objects. It converts Python objects
    into dictionaries for JSON serialization.
    """
    def default(self, obj):
        if isinstance(obj, set):
            return list(obj) # Convert sets to lists
        # ResourceNodes are static definitions and should not be saved.
        if isinstance(obj, ResourceNode):
            return None # This will result in 'null' in the JSON, which is fine.
        if isinstance(obj, (Player, NPC, Monster, Item, Quest, Skill, Faction, Ability, Recipe)):
            # Add a __class__ key to identify the object type during decoding
            d = {'__class__': obj.__class__.__name__}
            # For Quests and Items, which are defined centrally, we only need to save
            # their unique name. The stateful part (progress) is handled separately.
            if isinstance(obj, (Quest, Item, Recipe, Ability)):
                 d['name'] = obj.name
                 return d
            # For other objects, we serialize their full state
            # Support objects that use __dict__ and those that are __slots__-only
            obj_dict = {}
            if hasattr(obj, '__dict__'):
                obj_dict.update(obj.__dict__)
            else:
                slots = getattr(obj, '__slots__', ())
                for slot in slots:
                    if hasattr(obj, slot):
                        obj_dict[slot] = getattr(obj, slot)
            # Exclude non-serializable utility objects
            if isinstance(obj, ProceduralQuestGiver): # Exclude all blueprint/generator attributes
                obj_dict.pop('quest_generator', None)
                obj_dict.pop('templates', None)
                obj_dict.pop('reputation_quests', None)
            # Preserve NPC schedules so they can be saved/loaded as part of game state
            if isinstance(obj, NPC):
                # Ensure schedules (tuples) are serialized correctly (JSON will convert tuples to lists)
                if hasattr(obj, 'schedule') and obj.schedule is not None:
                    obj_dict['schedule'] = [list(entry) if isinstance(entry, tuple) else entry for entry in obj.schedule]
            d.update(obj_dict)
            return d
        return super().default(obj)

def decode_game_object(dct):
    """
    A custom JSON decoder hook. It checks for the '__class__' key to
    reconstruct the original Python objects from dictionaries.
    """
    if '__class__' in dct:
        class_name = dct.pop('__class__')
        
        # These classes are templates; we just need their name to look them up later.
        # The actual object will be retrieved from the master world data.
        if class_name in ['Quest', 'Item', 'Weapon', 'Armor', 'Consumable', 'Spellbook', 'RecipeScroll', 'Key', 'Recipe', 'Ability', 'Word']:
            return dct['name'] # Return the name as a placeholder

        # For stateful objects, we reconstruct them.
        cls = globals().get(class_name)
        if cls:
            # This is a simplified reconstruction. It assumes the constructor
            # can be called with the dictionary keys as arguments.
            # A more robust implementation might have `from_dict` classmethods.
            obj = cls.__new__(cls) # Create a new instance without calling __init__

            # Special handling for player location (JSON saves tuples as lists)
            if class_name == 'Player' and 'location' in dct and isinstance(dct['location'], list):
                dct['location'] = tuple(dct['location'])

            # Re-convert list back to set for specific attributes
            if 'skills_affected_this_turn' in dct:
                dct['skills_affected_this_turn'] = set(dct['skills_affected_this_turn'])

            # Convert deserialized schedule lists back to tuples for NPCs
            if class_name == 'NPC' and 'schedule' in dct and isinstance(dct['schedule'], list):
                new_sched = []
                for entry in dct['schedule']:
                    if isinstance(entry, list) and len(entry) >= 2:
                        # turn may be serialized as int/float; ensure int
                        try:
                            turn_val = int(entry[0])
                        except Exception:
                            turn_val = entry[0]
                        new_sched.append((turn_val, entry[1]))
                    else:
                        new_sched.append(entry)
                dct['schedule'] = new_sched

            # Populate attributes robustly to support classes that declare __slots__
            for key, value in dct.items():
                try:
                    setattr(obj, key, value)
                except Exception:
                    # Fall back to __dict__ when available
                    if hasattr(obj, '__dict__'):
                        obj.__dict__[key] = value
            return obj
    return dct


# --- Optional faster serializer helpers ---
try:
    import orjson
    _HAS_ORJSON = True
except Exception:
    _HAS_ORJSON = False


def dumps(obj):
    """Serialize to JSON string. Uses orjson if available for speed."""
    if _HAS_ORJSON:
        # orjson returns bytes
        def _default(o):
            return GameEncoder().default(o)
        return orjson.dumps(obj, default=_default).decode('utf-8')
    else:
        return json.dumps(obj, cls=GameEncoder)


def loads(s):
    """Deserialize JSON string to Python objects using existing decoder logic."""
    # Use Python's json.loads with the decoder hook for compatibility
    return json.loads(s, object_hook=decode_game_object)


def save_to_file(obj, path):
    """Write JSON to file. Uses binary mode for orjson when available."""
    if _HAS_ORJSON:
        with open(path, 'wb') as f:
            def _default(o):
                return GameEncoder().default(o)
            f.write(orjson.dumps(obj, default=_default))
    else:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(obj, f, cls=GameEncoder)


def load_from_file(path):
    """Read JSON from file and decode to Python objects."""
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()
    return loads(text)
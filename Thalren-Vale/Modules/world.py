from .item import Item, Weapon, Armor, Consumable, Spellbook, Word, RecipeScroll, healing_potion, mana_potion
from .monster import *
from .npc import NPC, Shopkeeper, QuestGiver, Banker, Guard, ProceduralQuestGiver, Innkeeper
from .quest import Quest
from .ability import heal_light, Ability
from .recipe import Recipe
from .faction import Faction
from .resource_node import ResourceNode
from .world_data import thalren_vale_map_25x25
from .quest_generator import QuestTemplate, QuestGenerator

# --- Items ---
iron_sword = Weapon("Iron Sword", "A well-crafted sword made of solid iron.", value=100, attack_bonus=10)
iron_armor = Armor("Iron Armor", "Sturdy armor made from interlocking iron plates.", value=120, defense_bonus=10)
mystical_herb = Item("Mystical Herb", "A rare herb that glows with a faint, silvery light.", value=50)
greater_healing_potion = Consumable("Greater Healing Potion", "A potent brew that restores a large amount of health.", value=100, effect="heal", amount=75)
pickaxe = Item("Pickaxe", "A sturdy pickaxe for mining.", value=25)
axe = Item("Axe", "A simple axe for chopping wood.", value=20)
fishing_rod = Item("Fishing Rod", "A simple rod for catching fish.", value=15)
raw_trout = Item("Raw Trout", "A fresh, uncooked trout.", value=4)
logs = Item("Logs", "A bundle of sturdy logs.", value=2)
iron_ore = Item("Iron Ore", "A chunk of grey, unrefined iron.", value=5)
iron_bar = Item("Iron Bar", "A bar of refined iron.", value=15)
cooked_trout = Consumable("Cooked Trout", "A perfectly cooked trout. Restores a good amount of health.", value=10, effect="heal", amount=40)
stolen_goods = Item("Stolen Goods", "A crate of goods marked with the emblem of a local trader.", value=0, quest_item=True)
silver_locket = Item("Silver Locket", "A beautiful silver locket, clearly cherished by its owner.", value=50, quest_item=True)
cracked_runic_tablet = Word("Cracked Runic Tablet", "A stone tablet fragment covered in strange, unsettling symbols. It hums with a faint, corrupted energy.", value=0, quest_item=True)
torn_cultist_robe = Item("Torn Cultist Robe", "A scrap of dark cloth, torn from a robe. It bears a strange, unsettling symbol.", value=0, quest_item=True)
protective_charm = Item("Protective Charm", "A small, intricately carved wooden charm that radiates a faint, warm energy.", value=0, quest_item=True)
leather = Item("Leather", "A piece of cured animal hide.", value=10)
thread = Item("Thread", "A spool of sturdy thread.", value=2)
sturdy_leather_gloves = Armor("Sturdy Leather Gloves", "Well-made gloves that offer decent protection.", value=50, defense_bonus=2)
fine_leather_boots = Armor("Fine Leather Boots", "Boots made of high-quality leather, offering good protection and comfort.", value=100, defense_bonus=3)
ancient_relic = Item("Ancient Relic", "A small, dark stone that feels cold to the touch. It seems to absorb light.", value=200)
poisoned_stream_water = Item("Vial of Poisoned Water", "A vial of murky water that swirls with an unnatural, sickly green color.", value=0, quest_item=True)
guild_ledger = Item("Suspicious Ledger", "A Guild ledger with strange, coded entries and payments to unknown parties.", value=0, quest_item=True)
forbidden_wordbinding_rune = Word("Forbidden Rune", "A rune of immense power that feels dangerous to even hold.", value=500)
word_of_deception = Word("Word of Deception", "A rune that seems to shift and blur when you try to focus on it.", value=200)
shadowsilk = Item("Shadowsilk", "A bolt of shimmering, dark silk that seems to absorb light.", value=250)
valuable_caravan_goods = Item("Valuable Caravan Goods", "A crate of valuable, unmarked goods.", value=0, quest_item=True)
orb_of_obfuscation = Item("Orb of Obfuscation", "A smoky quartz orb that clouds the minds of those who gaze into it.", value=0, quest_item=True)
hunters_medallion = Item("Hunter's Medallion", "A medallion that grants the wearer an uncanny ability to track beasts.", value=0, quest_item=True)
guild_trade_manifest = Item("Guild Trade Manifest", "A manifest that grants access to rare and exotic goods from distant lands.", value=0, quest_item=True)
word_of_fury = Word("Word of Fury", "A rune that pulses with raw, aggressive energy.", value=300)

# --- Resource Nodes ---
tree = ResourceNode("Tree", "A tall, sturdy oak tree, perfect for chopping.", "chop", "Woodcutting", "Axe", logs, 1, 10)
iron_vein = ResourceNode("Iron Vein", "A rock face with dark streaks of iron.", "mine", "Mining", "Pickaxe", iron_ore, 1, 25)
river_fishing_spot = ResourceNode("Fishing Spot", "The river here is deep and teeming with fish.", "fish", "Fishing", "Fishing Rod", raw_trout, 1, 10)

# --- Recipes ---
recipe_iron_sword = Recipe("Iron Sword", {"Iron Bar": 5}, iron_sword, station="Anvil", skill_req=("Smithing", 5))
recipe_iron_armor = Recipe("Iron Armor", {"Iron Bar": 8}, iron_armor, station="Anvil", skill_req=("Smithing", 8))
recipe_sturdy_gloves = Recipe("Sturdy Leather Gloves", {"Leather": 4, "Thread": 2}, sturdy_leather_gloves, skill_req=("Crafting", 3))
recipe_fine_boots = Recipe("Fine Leather Boots", {"Leather": 6, "Thread": 3}, fine_leather_boots, skill_req=("Crafting", 5))
scroll_sturdy_gloves = RecipeScroll("Recipe: Sturdy Gloves", "A scroll detailing how to craft sturdy leather gloves.", value=100, recipe=recipe_sturdy_gloves)
scroll_fine_boots = RecipeScroll("Recipe: Fine Boots", "A scroll detailing how to craft fine leather boots.", value=150, recipe=recipe_fine_boots)
default_recipes = [recipe_iron_sword, recipe_iron_armor]
smelting_recipes = [Recipe("Iron Bar", {"Iron Ore": 1}, iron_bar, station="Forge", skill_req=("Smelting", 1))]

# --- Cooking Recipes ---
cooking_recipes = [
    Recipe("Cooked Trout", {"Raw Trout": 1}, cooked_trout, station="Campfire", skill_req=("Cooking", 1))
]

# --- Herblore Recipes ---
herblore_recipes = [
    Recipe("Greater Healing Potion", {"Mystical Herb": 1}, greater_healing_potion, skill_req=("Herblore", 1))
]

# --- Wordbinding Abilities & Combinations ---
# Define the abilities that can be created
fire_bolt_spell = Ability("Fire Bolt", "A focused bolt of pure fire.", mana_cost=5, effect={'type': 'damage', 'amount': 20})
ice_shard_spell = Ability("Ice Shard", "A shard of magical ice that can stun enemies.", mana_cost=10, effect={'type': 'damage', 'amount': 15}, status_effect={'type': 'stun', 'duration': 1})
shadow_cloak_spell = Ability("Shadow Cloak", "Wrap yourself in shadows, increasing your defense.", mana_cost=12, status_effect={'type': 'defense_buff', 'amount': 5, 'duration': 3})
venomous_cloud_spell = Ability("Venomous Cloud", "Conjure a cloud of poison that damages an enemy over time.", mana_cost=15, status_effect={'type': 'poison', 'damage': 8, 'duration': 4})
fireball_spell = Ability("Fireball", "A large, explosive ball of fire.", mana_cost=25, effect={'type': 'damage', 'amount': 60})

# Word combinations - A dictionary of valid word bindings
# The key is a tuple of sorted word names.
word_combinations = {
    tuple(sorted(("Word of Fire", "Word of Bolt"))): fire_bolt_spell,
    tuple(sorted(("Word of Water", "Word of Air"))): ice_shard_spell,
    tuple(sorted(("Word of Shadow", "Word of Air"))): shadow_cloak_spell,
    tuple(sorted(("Word of Venom", "Word of Air"))): venomous_cloud_spell,
    # A 3-word combination for higher-level players
    tuple(sorted(("Word of Fire", "Word of Air", "Word of Power"))): fireball_spell,
}

# --- Factions ---
factions = {
    "villagers": Faction("Rivenshade Villagers", "The common folk of the vale."),
    "merchant_guild": Faction("Merchant Guild", "A powerful guild controlling most trade."),
    "town_guard": Faction("Town Guard", "The protectors of Rivenshade."),
    "bandits": Faction("Bandits", "Outlaws who prey on travelers."),
    "stonebound": Faction("The Stonebound", "A stoic group of blacksmiths, miners, and artisans."),
    "whispered_hand": Faction("The Whispered Hand", "A clandestine network of spies and thieves operating in the shadows."),
    "order_of_dawn": Faction("The Order of Dawn", "A devout order of knights and priests dedicated to purging corruption."),
    "cult_of_the_pact": Faction("Cult of the Forgotten Pact", "A secretive cult with mysterious ties to the mountain's ancient power."),
    "hunters": Faction("The Hunters", "A rugged group of trackers and monster slayers who protect the vale's wilds.")
}

# --- Quests ---
# (Quests defined earlier... truncated for brevity)

# --- Compatibility exports ---
# Create a simple monster mapping keyed by the strings used in world data.
from .dungeon_generator import DungeonGenerator

def _norm_keys(name):
    # Produce multiple likely key variants for a monster name
    variants = set()
    variants.add(name)
    lname = name.lower()
    variants.add(lname)
    variants.add(lname.replace(' ', '_'))
    variants.add(lname.replace('-', '_'))
    variants.add(lname.replace(' ', ''))
    variants.add(lname.replace('-', ''))
    return variants

monster_mapping = {}
# Manual mappings to known monster classes
_manual = {
    'goblin': Goblin,
    'orc': Orc,
    'slime': Slime,
    'skeleton': Skeleton,
    'zombie': Zombie,
    'dire_wolf': DireWolf,
    'dire wolf': DireWolf,
    'troll': Troll,
    'bandit': Bandit,
    'bandit_leader': BanditLeader,
    'bandit leader': BanditLeader,
    'wild_boar': WildBoar,
    'wild boar': WildBoar,
    'giant_spider': GiantSpider,
    'giant spider': GiantSpider,
    'river_serpent': RiverSerpent,
    'river serpent': RiverSerpent,
    'lake_serpent': RiverSerpent,
    'spectral_wolf': SpectralWolf,
    'spectral wolf': SpectralWolf,
    'ashbound_cultist': AshboundCultist,
    'ashbound cultist': AshboundCultist,
    'fire_spirit': FireSpirit,
    'fire spirit': FireSpirit,
    'giant_eagle': GiantEagle,
    'giant eagle': GiantEagle,
    'cult_fanatic': CultFanatic,
    'cult fanatic': CultFanatic,
    'cultist-aligned bandit': CultistBandit,
    'cultist aligned bandit': CultistBandit,
    'cultist_aligned_bandit': CultistBandit,
    'thalraxos': Thalraxos,
    'mimic': Mimic,
    'shadow_wolf': ShadowWolf,
    'shadow wolf': ShadowWolf,
    'shadow cultist': ShadowCultist,
    'ash_titan': AshTitan,
    'ash titan': AshTitan,
    'ancient_guardian': AncientGuardian,
    'ancient guardian': AncientGuardian,
    'lake_serpent': LakeSerpent,
    'lake serpent': LakeSerpent,
    'roc': GiantEagle,
}
for key, cls in _manual.items():
    for v in _norm_keys(key):
        monster_mapping[v] = cls

# For any remaining classes defined in this module, register them by a cleaned name
_for_registration = [Goblin, Orc, Slime, Skeleton, Zombie, DireWolf, Troll, Bandit, BanditLeader, WildBoar, GiantSpider, RiverSerpent, LakeSerpent, SpectralWolf, AshboundCultist, FireSpirit, AshTitan, AncientGuardian, GiantEagle, Thalraxos, Mimic, ShadowWolf, ShadowCultist, CultFanatic, CultistBandit]
for cls in _for_registration:
    k = cls.__name__.lower()
    monster_mapping[k] = cls

# Build a lightweight `world` structure usable by the engine:
# - `grid` is the 25x25 map from world_data
# - `special` maps named special locations (towns, villages, forts, special) to their data
world = {
    'grid': thalren_vale_map_25x25,
    'special': {}
}
for r, row in enumerate(thalren_vale_map_25x25):
    for c, tile in enumerate(row):
        ttype = tile.get('type')
        if ttype in ('town', 'village', 'camp', 'special', 'fort'):
            # Use the tile name as the key
            world['special'][tile['name']] = tile

# Provide a dungeon generator instance bound to the monster mapping
try:
    dungeon_generator = DungeonGenerator(monster_mapping)
except Exception:
    dungeon_generator = None

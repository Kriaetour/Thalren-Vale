from Modules.event_manager import event_manager
from Modules.quest import Quest
from Modules.player import Player
from Modules.item import Item

p = Player('Hero')
q = Quest('Fetch','desc',{'type':'fetch','target':'apple','count':1}, reward={'gold':10,'item': Item('Apple','desc')})

print('listeners before:', event_manager.listeners.get('on_player_stats_changed'))

def stats(**kwargs):
    print('stats listener called', kwargs)

event_manager.register_listener('on_player_stats_changed', stats)
print('listeners after reg:', event_manager.listeners.get('on_player_stats_changed'))

p.inventory.append(Item('Apple','desc'))
q.complete(p)
print('done')

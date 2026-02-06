import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from Modules import json_utils
obj={'foo':1,'bar':[1,2,3]}
path='temp_test_save.json'
json_utils.save_to_file(obj,path)
print('Wrote',os.path.getsize(path),'bytes')
loaded=json_utils.load_from_file(path)
print('Loaded == obj?', loaded==obj)
os.remove(path)

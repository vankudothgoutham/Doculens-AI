"""Small process-local cache for validated answers."""
from collections import OrderedDict
from copy import deepcopy
from threading import Lock
from time import monotonic

_entries = OrderedDict()
_lock = Lock()
TTL = 900
LIMIT = 128

def get(key):
    with _lock:
        item = _entries.get(key)
        if not item:
            return None
        created, value = item
        if monotonic() - created > TTL:
            del _entries[key]
            return None
        _entries.move_to_end(key)
        return deepcopy(value)

def put(key, value):
    with _lock:
        _entries[key] = (monotonic(), deepcopy(value))
        _entries.move_to_end(key)
        while len(_entries) > LIMIT:
            _entries.popitem(last=False)

def remove_document(document_id):
    with _lock:
        for key in list(_entries):
            if key[0] == document_id:
                del _entries[key]

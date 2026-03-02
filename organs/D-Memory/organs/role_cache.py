from collections import OrderedDict
from threading import Lock
from typing import Optional, Dict

from role_profile import RoleProfile

class RoleCache:
    """
    LRU Cache for Role Profiles.
    """
    
    def __init__(self, max_size: int = 100):
        self.max_size = max_size
        self._cache: OrderedDict[str, RoleProfile] = OrderedDict()
        self._lock = Lock()
        self._hits = 0
        self._misses = 0
        
    def get(self, role_id: str) -> Optional[RoleProfile]:
        """
        Get a role profile from cache.
        Updates LRU order.
        """
        with self._lock:
            if role_id in self._cache:
                self._cache.move_to_end(role_id)
                self._hits += 1
                return self._cache[role_id]
            else:
                self._misses += 1
                return None
                
    def put(self, role_id: str, profile: RoleProfile):
        """
        Add a role profile to cache.
        Evicts least recently used item if full.
        """
        with self._lock:
            if role_id in self._cache:
                self._cache.move_to_end(role_id)
            else:
                if len(self._cache) >= self.max_size:
                    self._cache.popitem(last=False)
            
            self._cache[role_id] = profile
            
    def invalidate(self, role_id: str):
        """
        Remove a role profile from cache.
        """
        with self._lock:
            if role_id in self._cache:
                del self._cache[role_id]
                
    def clear(self):
        """
        Clear the entire cache.
        """
        with self._lock:
            self._cache.clear()
            self._hits = 0
            self._misses = 0
            
    def get_stats(self) -> Dict:
        """
        Get cache statistics.
        """
        with self._lock:
            total = self._hits + self._misses
            hit_rate = self._hits / total if total > 0 else 0.0
            
            return {
                'size': len(self._cache),
                'max_size': self.max_size,
                'hits': self._hits,
                'misses': self._misses,
                'hit_rate': hit_rate
            }

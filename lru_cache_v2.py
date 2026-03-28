#!/usr/bin/env python3
"""lru_cache_v2 - LRU cache with TTL."""
import argparse, time, sys

class Node:
    def __init__(self, key, val, ttl=None):
        self.key = key; self.val = val; self.prev = None; self.next = None
        self.expires = time.time() + ttl if ttl else None

class LRUCache:
    def __init__(self, capacity=100):
        self.cap = capacity; self.cache = {}
        self.head = Node(None, None); self.tail = Node(None, None)
        self.head.next = self.tail; self.tail.prev = self.head
        self.hits = 0; self.misses = 0
    def _remove(self, node):
        node.prev.next = node.next; node.next.prev = node.prev
    def _add_front(self, node):
        node.next = self.head.next; node.prev = self.head
        self.head.next.prev = node; self.head.next = node
    def get(self, key):
        if key in self.cache:
            node = self.cache[key]
            if node.expires and time.time() > node.expires:
                self._remove(node); del self.cache[key]; self.misses += 1; return None
            self._remove(node); self._add_front(node); self.hits += 1; return node.val
        self.misses += 1; return None
    def put(self, key, val, ttl=None):
        if key in self.cache:
            self._remove(self.cache[key]); del self.cache[key]
        node = Node(key, val, ttl); self.cache[key] = node; self._add_front(node)
        if len(self.cache) > self.cap:
            lru = self.tail.prev; self._remove(lru); del self.cache[lru.key]
    def stats(self):
        total = self.hits + self.misses
        ratio = self.hits / total * 100 if total else 0
        print(f"Size: {len(self.cache)}/{self.cap}")
        print(f"Hits: {self.hits}, Misses: {self.misses}, Ratio: {ratio:.1f}%")

def main():
    p = argparse.ArgumentParser(description="LRU cache with TTL")
    p.add_argument("--demo", action="store_true", default=True)
    a = p.parse_args()
    cache = LRUCache(5)
    for i in range(8): cache.put(f"k{i}", f"v{i}")
    print("After inserting k0-k7 (cap=5):")
    for i in range(8):
        v = cache.get(f"k{i}")
        print(f"  k{i} -> {v}")
    cache.stats()
    print("\nTTL test:")
    cache.put("temp", "expires", ttl=0.1)
    print(f"  Before: {cache.get('temp')}")
    time.sleep(0.15)
    print(f"  After 0.15s: {cache.get('temp')}")

if __name__ == "__main__": main()

"""Test voice agent speed with optimizations"""
import requests
import time

print("="*80)
print("SPEED TEST - Voice Agent Search Performance")
print("="*80)

queries = [
    "Find Nike shoes",
    "Search for MacBook",
    "Show me Sony headphones",
    "Find Nike shoes"  # This should be INSTANT due to cache
]

for i, query in enumerate(queries, 1):
    print(f"\n{i}. Testing: '{query}'")
    
    start = time.time()
    r = requests.get('http://localhost:8001/search', params={'q': query})
    elapsed = time.time() - start
    
    results = r.json()
    
    cache_status = " [CACHED ⚡]" if elapsed < 0.1 else ""
    print(f"   ⏱️  Response time: {elapsed:.3f}s{cache_status}")
    print(f"   📦 Found: {len(results)} products")
    if results:
        print(f"   🎯 Top result: {results[0]['name']}")

print("\n" + "="*80)
print("✅ Speed test complete!")
print("   First search: ~1-2s (generates embedding)")
print("   Cached search: <0.1s (instant!)")
print("="*80)

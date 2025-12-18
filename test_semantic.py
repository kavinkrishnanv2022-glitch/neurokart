import requests

# Test with semantic descriptions
tests = {
    'laptop coding': 'MacBook Pro M3',
    'office chair': 'Herman Miller Aeron',
    'vacuum cleaner': 'Dyson V15 Detect',
    'mechanical keyboard': 'Keychron Q1 Pro'
}

print("Testing semantic search with descriptions:\n" + "="*80)
for query, expected in tests.items():
    print(f"\n🔍 '{query}' (expecting: {expected})")
    r = requests.get('http://localhost:8001/search', params={'q': query})
    results = r.json()
    if results:
        for i, result in enumerate(results[:3], 1):
            match = "✓" if expected.lower() in result['name'].lower() else "✗"
            print(f"   {i}. [{match}] {result['name']}: {result['similarity']:.3f}")
    else:
        print("   ❌ NO RESULTS")

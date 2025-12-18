"""Test search for all seed products to verify relevance"""
import requests

products_to_test = [
    "MacBook Pro M3",
    "Nike Pegasus 40",
    "Sony WH-1000XM5",
    "Logitech MX Master 3S",
    "Kindle Paperwhite",
    "Dyson V15 Detect",
    "Arduino Starter Kit",
    "Herman Miller Aeron",
    "Raspberry Pi 5",
    "Keychron Q1 Pro"
]

print("Testing search relevance for all products\n" + "="*80)

issues_found = []

for product in products_to_test:
    print(f"\n🔍 Searching for: {product}")
    try:
        r = requests.get('http://localhost:8001/search', params={'q': product}, timeout=5)
        results = r.json()
        
        if results:
            print(f"   Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                similarity = result['similarity']
                name = result['name']
                # Check if the search term is somewhat related to result
                is_relevant = any(word.lower() in name.lower() for word in product.split() if len(word) > 2)
                relevance_mark = "✓" if is_relevant else "✗"
                print(f"   {i}. [{relevance_mark}] {name} (similarity: {similarity:.3f})")
                
                # Flag if irrelevant product has high similarity
                if not is_relevant and similarity > 0.5:
                    issues_found.append({
                        'search': product,
                        'result': name,
                        'similarity': similarity
                    })
        else:
            print("   ⚠️  No results found")
    except Exception as e:
        print(f"   ❌ Error: {e}")

print("\n" + "="*80)
if issues_found:
    print(f"\n⚠️  Found {len(issues_found)} relevance issues:")
    for issue in issues_found:
        print(f"   • '{issue['search']}' returned '{issue['result']}' (similarity: {issue['similarity']:.3f})")
    print("\n💡 Recommendation: Increase similarity threshold to 0.65 or higher")
else:
    print("\n✅ All search results are relevant!")

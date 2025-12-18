import requests

products = ['MacBook Pro M3', 'Sony WH-1000XM5', 'Herman Miller Aeron', 'Dyson V15']

for product in products:
    print(f"\n🔍 Searching for: {product}")
    r = requests.get('http://localhost:8001/search', params={'q': product})
    results = r.json()
    if results:
        for result in results:
            print(f"  • {result['name']}: similarity {result['similarity']:.4f}")
    else:
        print("  ❌ NO RESULTS (threshold too high)")

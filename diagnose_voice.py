"""
Voice Assistant Diagnostic Report
==================================
"""
import requests
import time

print("="*80)
print("🔍 VOICE ASSISTANT DIAGNOSTIC")
print("="*80)

# 1. Check Services
print("\n1. SERVICE STATUS:")
services = {
    "Frontend (Streamlit)": "http://localhost:8501",
    "Product Service": "http://localhost:8001",
    "Auth Service": "http://localhost:8002",
    "Order Service": "http://localhost:8003"
}

for name, url in services.items():
    try:
        r = requests.get(url, timeout=2)
        print(f"   ✅ {name}: Running (Status {r.status_code})")
    except:
        print(f"   ❌ {name}: Not responding")

# 2. Test Search Speed
print("\n2. SEARCH PERFORMANCE:")
queries = ["Nike shoes", "MacBook", "Sony"]
for q in queries:
    start = time.time()
    r = requests.get("http://localhost:8001/search", params={"q": q}, timeout=5)
    elapsed = time.time() - start
    results = len(r.json())
    cache = " [CACHED]" if elapsed < 0.15 else ""
    print(f"   '{q}': {elapsed:.3f}s → {results} results{cache}")

# 3. Test Agent
print("\n3. AGENT FUNCTIONALITY:")
from agent_brain import NeuroSiri
agent = NeuroSiri()

tests = [
    ("Search", "Find Nike shoes"),
    ("Context", "How much is it?"),
    ("Info", "Tell me about it")
]

for test_name, cmd in tests:
    start = time.time()
    try:
        response = agent.process_command(cmd)
        elapsed = time.time() - start
        status = "✅" if len(response) > 10 else "⚠️"
        print(f"   {status} {test_name}: {elapsed:.3f}s")
    except Exception as e:
        print(f"   ❌ {test_name}: Error - {e}")

# 4. Check Streamlit App
print("\n4. STREAMLIT APP:")
try:
    r = requests.get("http://localhost:8501", timeout=3)
    if r.status_code == 200:
        print("   ✅ App accessible at http://localhost:8501")
        print("   📱 Open in browser and go to '🎙️ Voice Assistant' tab")
        print("   💬 Use the TEXT INPUT box (no microphone needed!)")
    else:
        print(f"   ⚠️ App returned status {r.status_code}")
except Exception as e:
    print(f"   ❌ Cannot reach app: {e}")

# 5. Recommendations
print("\n5. TESTING INSTRUCTIONS:")
print("   1. Open http://localhost:8501 in your browser")
print("   2. Go to '🎙️ Voice Assistant' tab")
print("   3. Type in the text box: 'Find Nike shoes'")
print("   4. Click 'Send' button")
print("   5. Response should appear in <1 second!")
print("\n   ✨ Microphone is OPTIONAL - text interface works great!")

print("\n6. COMMON ISSUES & FIXES:")
print("   ❌ Mic not working → Use text input instead")
print("   ❌ Slow response → First query is slower (cache warming)")
print("   ❌ No audio output → pyttsx3 needs system audio drivers")
print("   ✅ Text chat always works - no dependencies!")

print("\n" + "="*80)
print("✅ DIAGNOSTIC COMPLETE")
print("="*80)

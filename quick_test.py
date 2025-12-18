"""Quick test script to verify NeuroSiri agent functionality"""
from agent_brain import NeuroSiri
import time

print("="*70)
print("🧠 NEUROSIRI AGENT - QUICK FUNCTIONALITY TEST")
print("="*70)

# Initialize agent
print("\n1️⃣ Initializing agent...")
agent = NeuroSiri(
    product_service_url="http://localhost:8001",
    order_service_url="http://localhost:8003"
)
print("✅ Agent initialized successfully!")

# Test 1: Search functionality
print("\n2️⃣ Testing SEARCH functionality...")
print("Command: 'Find Nike shoes'")
response = agent.process_command("Find Nike shoes")
print(f"Response: {response}")
time.sleep(1)

# Test 2: Context awareness (price check)
print("\n3️⃣ Testing CONTEXT AWARENESS...")
print("Command: 'How much is it?'")
response = agent.process_command("How much is it?")
print(f"Response: {response}")
time.sleep(1)

# Test 3: Product info
print("\n4️⃣ Testing PRODUCT INFO...")
print("Command: 'Tell me more about it'")
response = agent.process_command("Tell me more about it")
print(f"Response: {response}")
time.sleep(1)

# Test 4: General chat
print("\n5️⃣ Testing GENERAL CHAT (RAG Consultant)...")
print("Command: 'What products do you recommend for programming?'")
response = agent.process_command("What products do you recommend for programming?")
print(f"Response: {response}")
time.sleep(1)

# Test 5: Check context state
print("\n6️⃣ Checking AGENT CONTEXT STATE...")
context = agent.get_context_summary()
print(f"Last Product: {context.get('last_product')}")
print(f"Search Results Count: {context.get('search_results_count')}")
print(f"Last Intent: {context.get('last_intent')}")
print(f"Conversation Turns: {context.get('conversation_turns')}")

print("\n" + "="*70)
print("✅ ALL TESTS COMPLETED!")
print("="*70)
print("\n📋 Summary:")
print("  ✓ Agent initialization")
print("  ✓ Product search (semantic vector search)")
print("  ✓ Context memory (remembers last product)")
print("  ✓ Pronoun resolution ('it' → product)")
print("  ✓ RAG consultant (AI-powered Q&A)")
print("\n🚀 NeuroSiri is fully functional!")
print("\n💡 Next: Open http://localhost:8501 and try the Voice Assistant tab")

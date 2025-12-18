"""
Quick Voice Agent Tester - No Mic Required
Test the voice agent functionality via text input
"""
from agent_brain import NeuroSiri
import time

print("="*80)
print("🧠 VOICE AGENT SIMULATOR - Text Interface")
print("="*80)
print("Testing without microphone - simulating voice commands\n")

agent = NeuroSiri()

# Simulate common voice commands
test_commands = [
    "Find Nike shoes",
    "How much is it?",
    "Search for MacBook",
    "Tell me about it",
    "Buy it",
]

for i, command in enumerate(test_commands, 1):
    print(f"\n{'='*80}")
    print(f"🗣️  USER SAYS: '{command}'")
    print("-"*80)
    
    start = time.time()
    response = agent.process_command(command)
    elapsed = time.time() - start
    
    print(f"🤖 AGENT RESPONDS: {response}")
    print(f"⏱️  Response time: {elapsed:.3f}s")
    
print(f"\n{'='*80}")
print("✅ All commands tested successfully!")
print("\nISSUES TO CHECK IN STREAMLIT:")
print("1. Microphone permission in browser")
print("2. pyttsx3 audio output (may need system audio drivers)")
print("3. streamlit-mic-recorder compatibility")
print("="*80)

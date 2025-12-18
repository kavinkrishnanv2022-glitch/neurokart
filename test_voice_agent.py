from agent_brain import NeuroSiri

agent = NeuroSiri()

tests = [
    'Find Nike shoes',
    'Search for MacBook',
    'Show me Sony headphones',
    'Looking for Arduino',
    'I need a vacuum cleaner',
    'Find keyboards'
]

print("="*80)
print("VOICE AGENT TEST - Final Product Search Verification")
print("="*80)

for test in tests:
    print(f'\n🗣️  "{test}"')
    result = agent.process_command(test)
    print(f"🤖  {result}")

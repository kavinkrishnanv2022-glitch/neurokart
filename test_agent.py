"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                     NEUROSIRI AGENT TEST SCRIPT                              ║
║                                                                              ║
║  Purpose: Standalone testing of NeuroSiri without Streamlit                 ║
║  Usage:   python test_agent.py                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import sys
import time
from agent_brain import NeuroSiri

# ANSI color codes for terminal output
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header():
    """Print fancy test header."""
    print("\n" + "="*80)
    print(f"{Colors.BOLD}{Colors.BLUE}🧠 NeuroSiri Autonomous Agent - Test Suite{Colors.RESET}")
    print("="*80 + "\n")

def print_user(text):
    """Print user input."""
    print(f"{Colors.GREEN}👤 User:{Colors.RESET} {text}")

def print_agent(text):
    """Print agent response."""
    print(f"{Colors.BLUE}🤖 NeuroSiri:{Colors.RESET} {text}")

def print_context(context):
    """Print agent context state."""
    print(f"\n{Colors.YELLOW}📊 Context State:{Colors.RESET}")
    print(f"   Last Product: {context.get('last_product')}")
    print(f"   Search Results: {context.get('search_results_count')} items")
    print(f"   Last Intent: {context.get('last_intent')}")
    print(f"   Conversation Turns: {context.get('conversation_turns')}")

def test_conversation_flow():
    """
    Test a realistic multi-turn conversation with context tracking.
    """
    print_header()
    print(f"{Colors.BOLD}Test 1: Multi-Turn Conversation with Context{Colors.RESET}\n")
    
    # Initialize agent (no auth for testing search/info)
    agent = NeuroSiri(
        product_service_url="http://localhost:8001",
        order_service_url="http://localhost:8003"
    )
    
    conversation = [
        "Find Nike shoes",
        "How much is it?",
        "Tell me more about it",
        "What's the price?",
        "Show me gaming laptops instead"
    ]
    
    for command in conversation:
        print_user(command)
        response = agent.process_command(command)
        print_agent(response)
        print_context(agent.get_context_summary())
        print("-" * 80 + "\n")
        time.sleep(1)  # Simulate natural conversation pace

def test_intent_recognition():
    """
    Test intent classification accuracy.
    """
    print_header()
    print(f"{Colors.BOLD}Test 2: Intent Recognition Accuracy{Colors.RESET}\n")
    
    agent = NeuroSiri()
    
    test_cases = [
        ("Find wireless headphones", "SEARCH"),
        ("Buy the Nike shoes", "BUY"),
        ("I want to purchase it", "BUY"),
        ("How much does it cost?", "PRICE"),
        ("Tell me about this product", "INFO"),
        ("Can you lower the price to $50?", "NEGOTIATE"),
        ("Show my order history", "CHECK_ORDERS"),
        ("What's the weather like?", "CHAT")
    ]
    
    correct = 0
    total = len(test_cases)
    
    for command, expected_intent in test_cases:
        intent_data = agent._extract_intent(command)
        detected_intent = intent_data.get("intent", "UNKNOWN")
        
        is_correct = detected_intent == expected_intent
        correct += is_correct
        
        status = f"{Colors.GREEN}✓{Colors.RESET}" if is_correct else f"{Colors.RED}✗{Colors.RESET}"
        print(f"{status} \"{command}\"")
        print(f"   Expected: {expected_intent} | Detected: {detected_intent}")
        print()
    
    accuracy = (correct / total) * 100
    print(f"\n{Colors.BOLD}Accuracy: {accuracy:.1f}% ({correct}/{total}){Colors.RESET}\n")

def test_context_resolution():
    """
    Test pronoun resolution (it, that, them).
    """
    print_header()
    print(f"{Colors.BOLD}Test 3: Context Resolution (Pronouns){Colors.RESET}\n")
    
    agent = NeuroSiri()
    
    # Simulate finding a product first
    agent.current_context["last_product"] = {
        "id": 1,
        "name": "Nike Air Max",
        "price": 120.0,
        "description": "Comfortable running shoes"
    }
    
    test_pronouns = [
        "How much is it?",
        "Buy that",
        "Tell me about it",
        "What's the price of that?",
        "I want to purchase it"
    ]
    
    for command in test_pronouns:
        print_user(command)
        
        # Extract entities and resolve
        intent_data = agent._extract_intent(command)
        entities = agent._resolve_context(intent_data.get("entities", {}), command)
        
        resolved_product = entities.get("product_name", "NOT RESOLVED")
        
        if "Nike Air Max" in str(resolved_product):
            print(f"{Colors.GREEN}✓{Colors.RESET} Resolved → {resolved_product}")
        else:
            print(f"{Colors.RED}✗{Colors.RESET} Failed to resolve → {resolved_product}")
        print()

def test_api_integration():
    """
    Test actual API calls (requires services to be running).
    """
    print_header()
    print(f"{Colors.BOLD}Test 4: API Integration (Requires Running Services){Colors.RESET}\n")
    
    agent = NeuroSiri()
    
    print(f"{Colors.YELLOW}Testing Product Search API...{Colors.RESET}")
    results = agent._api_search_products("Nike shoes")
    
    if results:
        print(f"{Colors.GREEN}✓{Colors.RESET} Search API working - Found {len(results)} products")
        print(f"   First result: {results[0].get('name', 'Unknown')}")
    else:
        print(f"{Colors.RED}✗{Colors.RESET} Search API failed or no results")
    
    print(f"\n{Colors.YELLOW}Testing AI Consultant API...{Colors.RESET}")
    answer = agent._api_ask_consultant("What's the best laptop for gaming?")
    
    if "error" not in answer.lower() and "unavailable" not in answer.lower():
        print(f"{Colors.GREEN}✓{Colors.RESET} Consultant API working")
        print(f"   Response: {answer[:100]}...")
    else:
        print(f"{Colors.RED}✗{Colors.RESET} Consultant API failed")
        print(f"   Error: {answer}")

def test_error_handling():
    """
    Test error handling and edge cases.
    """
    print_header()
    print(f"{Colors.BOLD}Test 5: Error Handling & Edge Cases{Colors.RESET}\n")
    
    agent = NeuroSiri()
    
    edge_cases = [
        "",  # Empty input
        "asdfghjkl",  # Nonsense input
        "Buy",  # Missing product
        "How much?",  # No context
    ]
    
    for command in edge_cases:
        print_user(f"\"{command}\"")
        try:
            response = agent.process_command(command)
            print_agent(response)
            print(f"{Colors.GREEN}✓{Colors.RESET} Handled gracefully\n")
        except Exception as e:
            print(f"{Colors.RED}✗{Colors.RESET} Crashed: {e}\n")

def interactive_mode():
    """
    Interactive testing mode - chat with the agent.
    """
    print_header()
    print(f"{Colors.BOLD}Interactive Mode - Chat with NeuroSiri{Colors.RESET}")
    print(f"{Colors.YELLOW}(Type 'quit' to exit, 'context' to see state, 'reset' to clear context){Colors.RESET}\n")
    
    agent = NeuroSiri()
    
    while True:
        try:
            user_input = input(f"{Colors.GREEN}👤 You: {Colors.RESET}").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == "quit":
                print(f"\n{Colors.BLUE}Goodbye! 👋{Colors.RESET}\n")
                break
            
            if user_input.lower() == "context":
                print_context(agent.get_context_summary())
                continue
            
            if user_input.lower() == "reset":
                agent.reset_context()
                print(f"{Colors.YELLOW}🔄 Context reset{Colors.RESET}\n")
                continue
            
            response = agent.process_command(user_input)
            print_agent(response)
            print()
            
        except KeyboardInterrupt:
            print(f"\n\n{Colors.BLUE}Goodbye! 👋{Colors.RESET}\n")
            break
        except Exception as e:
            print(f"{Colors.RED}Error: {e}{Colors.RESET}\n")

def run_all_tests():
    """Run all automated tests."""
    try:
        test_conversation_flow()
        time.sleep(2)
        
        test_intent_recognition()
        time.sleep(2)
        
        test_context_resolution()
        time.sleep(2)
        
        test_api_integration()
        time.sleep(2)
        
        test_error_handling()
        
        print("\n" + "="*80)
        print(f"{Colors.BOLD}{Colors.GREEN}✓ All tests completed!{Colors.RESET}")
        print("="*80 + "\n")
        
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Tests interrupted by user{Colors.RESET}\n")
        sys.exit(0)

def main():
    """Main entry point."""
    print(f"\n{Colors.BOLD}NeuroSiri Test Script{Colors.RESET}")
    print("\nSelect test mode:")
    print("1. Run all automated tests")
    print("2. Interactive chat mode")
    print("3. Test intent recognition only")
    print("4. Test API integration only")
    print("5. Exit")
    
    try:
        choice = input(f"\n{Colors.YELLOW}Enter choice (1-5): {Colors.RESET}").strip()
        
        if choice == "1":
            run_all_tests()
        elif choice == "2":
            interactive_mode()
        elif choice == "3":
            test_intent_recognition()
        elif choice == "4":
            test_api_integration()
        elif choice == "5":
            print(f"{Colors.BLUE}Goodbye! 👋{Colors.RESET}\n")
            sys.exit(0)
        else:
            print(f"{Colors.RED}Invalid choice. Exiting.{Colors.RESET}\n")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print(f"\n\n{Colors.BLUE}Goodbye! 👋{Colors.RESET}\n")
        sys.exit(0)

if __name__ == "__main__":
    main()

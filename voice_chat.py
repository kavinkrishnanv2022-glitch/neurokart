"""
🎤 TERMINAL VOICE ASSISTANT - Windows Compatible
Simple command-line interface - type or speak commands
"""
from agent_brain import NeuroSiri
import time
import sys

# Colors for terminal
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header():
    print("\n" + "="*80)
    print(f"{Colors.BOLD}{Colors.BLUE}🎤 NeuroKart Voice Assistant - Terminal Interface{Colors.RESET}")
    print("="*80)
    print(f"{Colors.CYAN}Type your commands naturally (or use Windows Speech Recognition){Colors.RESET}")
    print(f"{Colors.YELLOW}Commands: 'exit', 'quit' to stop | 'help' for examples{Colors.RESET}\n")

def show_examples():
    """Show example commands."""
    examples = [
        ("🔍 Search", "Find Nike shoes"),
        ("💰 Price", "How much is it?"),
        ("ℹ️  Info", "Tell me about it"),
        ("🛒 Buy", "Buy it"),
        ("💵 Negotiate", "Can you do $50?"),
        ("📋 Orders", "Show my orders"),
    ]
    
    print(f"\n{Colors.CYAN}📚 Example Commands:{Colors.RESET}")
    for emoji_label, cmd in examples:
        print(f"  {emoji_label:15} → {Colors.GREEN}'{cmd}'{Colors.RESET}")
    print()

def main():
    """Main assistant loop."""
    print_header()
    
    # Initialize agent
    print(f"{Colors.CYAN}⚡ Initializing agent...{Colors.RESET}", end='', flush=True)
    agent = NeuroSiri()
    print(f"\r{Colors.GREEN}✅ Agent ready! Start chatting below.{Colors.RESET}\n")
    
    # Show examples
    show_examples()
    
    # Main loop
    conversation_count = 0
    
    while True:
        try:
            # Get user input
            user_text = input(f"{Colors.BOLD}{Colors.GREEN}👤 You:{Colors.RESET} ").strip()
            
            if not user_text:
                continue
            
            # Check for commands
            if user_text.lower() in ['exit', 'quit', 'stop', 'bye', 'goodbye']:
                print(f"\n{Colors.CYAN}👋 Goodbye! Thanks for using NeuroKart!{Colors.RESET}\n")
                break
            
            if user_text.lower() in ['help', '?', 'examples']:
                show_examples()
                continue
            
            # Process through agent
            conversation_count += 1
            start = time.time()
            
            try:
                response = agent.process_command(user_text)
                elapsed = time.time() - start
                
                # Display response with timing
                cache_indicator = " ⚡[CACHED]" if elapsed < 0.15 else ""
                print(f"\n{Colors.BOLD}{Colors.BLUE}🤖 NeuroKart:{Colors.RESET} {response}")
                print(f"{Colors.MAGENTA}⏱️  {elapsed:.3f}s{cache_indicator}{Colors.RESET}")
                
                # Show conversation stats
                if conversation_count % 5 == 0:
                    print(f"{Colors.CYAN}💬 Conversation: {conversation_count} exchanges{Colors.RESET}")
                
                print()
                
            except Exception as e:
                print(f"\n{Colors.RED}❌ Error: {e}{Colors.RESET}\n")
        
        except KeyboardInterrupt:
            print(f"\n\n{Colors.CYAN}👋 Interrupted. Goodbye!{Colors.RESET}\n")
            break
        except EOFError:
            print(f"\n\n{Colors.CYAN}👋 End of input. Goodbye!{Colors.RESET}\n")
            break

if __name__ == "__main__":
    print(f"\n{Colors.YELLOW}💡 TIP: Enable Windows Speech Recognition (Win+H) to speak!{Colors.RESET}")
    print(f"{Colors.YELLOW}   Your voice will be typed automatically in this terminal.{Colors.RESET}")
    
    try:
        main()
    except Exception as e:
        print(f"\n{Colors.RED}💥 Fatal error: {e}{Colors.RESET}\n")
        sys.exit(1)

"""
🎤 REAL VOICE INPUT - Windows Speech Recognition
Speak directly into your microphone - no typing needed!
"""
import win32com.client
import pythoncom
from agent_brain import NeuroSiri
import time
import sys

class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

class VoiceListener:
    """Windows Speech Recognition listener."""
    
    def __init__(self, agent):
        self.agent = agent
        self.listening = True
        
    def recognize_speech(self):
        """Use Windows Speech Recognition to listen."""
        try:
            # Initialize COM
            pythoncom.CoInitialize()
            
            # Create speech recognizer
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            listener = win32com.client.Dispatch("SAPI.SpSharedRecognizer")
            context = listener.CreateRecoContext()
            
            grammar = context.CreateGrammar()
            grammar.DictationSetState(1)
            
            print(f"\n{Colors.GREEN}🎤 LISTENING... Speak now!{Colors.RESET}")
            print(f"{Colors.YELLOW}(Speak clearly, then wait 2 seconds){Colors.RESET}\n")
            
            # Listen for speech
            while self.listening:
                result = context.WaitForNotifyEvent(2000)
                if result:
                    event = context.Events()
                    if event.Count > 0:
                        recognition = event.Item(0)
                        if recognition.RecoResult:
                            text = recognition.RecoResult.PhraseInfo.GetText()
                            return text.strip()
            
            return None
            
        except Exception as e:
            print(f"{Colors.RED}❌ Speech recognition error: {e}{Colors.RESET}")
            print(f"{Colors.YELLOW}💡 Make sure Windows Speech Recognition is enabled{Colors.RESET}")
            return None
        finally:
            pythoncom.CoUninitialize()

def main():
    """Main voice assistant loop."""
    print("\n" + "="*80)
    print(f"{Colors.BOLD}{Colors.BLUE}🎤 NeuroKart Voice Assistant - REAL VOICE MODE{Colors.RESET}")
    print("="*80)
    print(f"{Colors.CYAN}Speak naturally into your microphone!{Colors.RESET}\n")
    
    # Initialize agent
    print(f"{Colors.CYAN}Initializing...{Colors.RESET}")
    agent = NeuroSiri()
    listener = VoiceListener(agent)
    print(f"{Colors.GREEN}✅ Ready! Start speaking!{Colors.RESET}\n")
    
    while True:
        try:
            # Listen for voice
            user_text = listener.recognize_speech()
            
            if user_text:
                # Display what was heard
                print(f"\n{Colors.BOLD}{Colors.GREEN}👂 Heard:{Colors.RESET} \"{user_text}\"")
                
                # Check for exit
                if any(word in user_text.lower() for word in ['exit', 'quit', 'stop', 'goodbye']):
                    print(f"\n{Colors.CYAN}👋 Goodbye!{Colors.RESET}\n")
                    break
                
                # Process command
                print(f"{Colors.YELLOW}⚡ Processing...{Colors.RESET}")
                start = time.time()
                response = agent.process_command(user_text)
                elapsed = time.time() - start
                
                # Display response
                print(f"\n{Colors.BOLD}{Colors.BLUE}🤖 Response:{Colors.RESET} {response}")
                print(f"{Colors.CYAN}⏱️  {elapsed:.2f}s{Colors.RESET}\n")
                print("-"*80)
        
        except KeyboardInterrupt:
            print(f"\n\n{Colors.CYAN}👋 Stopped.{Colors.RESET}\n")
            break
        except Exception as e:
            print(f"\n{Colors.RED}❌ Error: {e}{Colors.RESET}\n")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n{Colors.RED}💥 Fatal error: {e}{Colors.RESET}\n")
        sys.exit(1)

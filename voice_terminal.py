"""
🎤 TERMINAL VOICE ASSISTANT
Speak directly into your microphone - responses in terminal
Uses sounddevice + vosk for offline speech recognition
"""
import sounddevice as sd
import numpy as np
import speech_recognition as sr
from agent_brain import NeuroSiri
import time
import sys
import wave
import tempfile

# Colors for terminal
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header():
    print("\n" + "="*80)
    print(f"{Colors.BOLD}{Colors.BLUE}🎤 NeuroKart Voice Assistant - Terminal Mode{Colors.RESET}")
    print("="*80)
    print(f"{Colors.CYAN}Speak naturally - I'm listening!{Colors.RESET}")
    print(f"{Colors.YELLOW}Commands: 'exit' or 'quit' to stop{Colors.RESET}\n")

def listen_for_command():
    """Listen to microphone and convert speech to text using sounddevice."""
    recognizer = sr.Recognizer()
    
    print(f"{Colors.GREEN}🎤 Listening... (speak now, press Ctrl+C when done){Colors.RESET}")
    
    try:
        # Record audio using sounddevice
        duration = 5  # seconds
        sample_rate = 16000
        
        print(f"{Colors.CYAN}Recording for {duration} seconds...{Colors.RESET}")
        audio_data = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='int16')
        sd.wait()
        
        print(f"{Colors.CYAN}🎧 Processing your voice...{Colors.RESET}")
        
        # Save to temporary WAV file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_wav:
            with wave.open(temp_wav.name, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(audio_data.tobytes())
            
            # Use speech recognition on the file
            with sr.AudioFile(temp_wav.name) as source:
                audio = recognizer.record(source)
                text = recognizer.recognize_google(audio)
                return text
        
    except KeyboardInterrupt:
        return None
    except sr.UnknownValueError:
        print(f"{Colors.RED}❌ Couldn't understand. Please speak clearly.{Colors.RESET}")
        return None
    except Exception as e:
        print(f"{Colors.RED}❌ Error: {e}{Colors.RESET}")
        return None

def main():
    """Main voice assistant loop."""
    print_header()
    
    # Initialize agent
    print(f"{Colors.CYAN}Initializing agent...{Colors.RESET}")
    agent = NeuroSiri()
    print(f"{Colors.GREEN}✅ Agent ready!{Colors.RESET}\n")
    
    # Main loop
    while True:
        # Listen for voice input
        user_text = listen_for_command()
        
        if user_text:
            # Display what user said
            print(f"\n{Colors.BOLD}{Colors.GREEN}👤 You said:{Colors.RESET} {user_text}")
            
            # Check for exit commands
            if user_text.lower() in ['exit', 'quit', 'stop', 'goodbye']:
                print(f"\n{Colors.CYAN}👋 Goodbye! Thanks for using NeuroKart!{Colors.RESET}\n")
                break
            
            # Process through agent
            print(f"{Colors.YELLOW}⚡ Processing...{Colors.RESET}")
            start = time.time()
            
            try:
                response = agent.process_command(user_text)
                elapsed = time.time() - start
                
                # Display response
                print(f"\n{Colors.BOLD}{Colors.BLUE}🤖 NeuroKart:{Colors.RESET} {response}")
                print(f"{Colors.CYAN}⏱️  Response time: {elapsed:.2f}s{Colors.RESET}\n")
                print("-"*80)
                
            except Exception as e:
                print(f"\n{Colors.RED}❌ Error processing command: {e}{Colors.RESET}\n")
        
        # Small delay before next listen
        time.sleep(0.5)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.CYAN}👋 Interrupted. Goodbye!{Colors.RESET}\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}💥 Fatal error: {e}{Colors.RESET}\n")
        sys.exit(1)

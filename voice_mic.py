"""
NeuroKart Voice Interface - MICROPHONE VERSION
Uses sounddevice library (works better on Windows than PyAudio)
"""

import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
import speech_recognition as sr
import os
import sys
import json
from agent_brain import NeuroSiri
import pyttsx3

# Initialize TTS engine (will be reinitialized for each speech to avoid issues)
engine = None

def speak(text):
    """Speak text using local TTS"""
    if not text or len(text.strip()) == 0:
        print("⚠️ Empty text, skipping speech")
        return
    
    print(f"🔊 Speaking: {text[:100]}..." if len(text) > 100 else f"🔊 Speaking: {text}")
    print(f"📏 Text length: {len(text)} characters")
    
    try:
        global engine
        
        # For very long text, break into sentences and speak each
        if len(text) > 300:
            print("📝 Breaking into sentences for better speech...")
            sentences = text.replace('! ', '!|').replace('. ', '.|').replace('? ', '?|').split('|')
            for i, sentence in enumerate(sentences):
                if sentence.strip():
                    print(f"  🗣️ Sentence {i+1}/{len(sentences)}: {sentence.strip()[:50]}...")
                    try:
                        engine = pyttsx3.init()
                        engine.setProperty('rate', 180)
                        engine.say(sentence.strip())
                        engine.runAndWait()
                        engine.stop()
                        del engine
                    except Exception as e:
                        print(f"  ⚠️ Error on sentence {i+1}: {e}")
                        continue
        else:
            # Short text - speak directly
            engine = pyttsx3.init()
            engine.setProperty('rate', 180)
            engine.say(text)
            engine.runAndWait()
            engine.stop()
            del engine
            
        print("✅ Speech completed successfully")
        
    except Exception as e:
        print(f"❌ TTS Error: {e}")
        import traceback
        traceback.print_exc()

def record_audio(duration=7, sample_rate=44100):
    """Record audio from microphone"""
    print("🎤 Recording... Speak now!")
    recording = sd.rec(int(duration * sample_rate), 
                       samplerate=sample_rate, 
                       channels=1, 
                       dtype='int16')
    sd.wait()  # Wait for recording to finish
    
    # Check audio level
    audio_level = np.abs(recording).mean()
    print(f"✅ Recording complete (Audio level: {audio_level:.2f})")
    
    if audio_level < 10:
        print("⚠️ Warning: Very low audio level detected. Speak louder or check microphone.")
    
    return recording, sample_rate

def recognize_speech(audio_data, sample_rate):
    """Convert audio to text using Google Speech Recognition"""
    try:
        # Save to temp file
        temp_file = "temp_audio.wav"
        write(temp_file, sample_rate, audio_data)
        
        # Check file size
        file_size = os.path.getsize(temp_file)
        print(f"📁 Audio file size: {file_size} bytes")
        
        # Use speech recognition
        recognizer = sr.Recognizer()
        recognizer.energy_threshold = 300  # Adjust sensitivity
        recognizer.dynamic_energy_threshold = True
        recognizer.pause_threshold = 0.8  # Seconds of silence before phrase is complete
        
        with sr.AudioFile(temp_file) as source:
            print("📊 Analyzing audio...")
            # Adjust for ambient noise
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print(f"🎚️ Energy threshold adjusted to: {recognizer.energy_threshold}")
            
            audio = recognizer.record(source)
            print(f"📦 Audio data length: {len(audio.get_raw_data())} bytes")
            
            # Try to recognize
            print("🌐 Sending to Google Speech Recognition...")
            try:
                text = recognizer.recognize_google(audio, language='en-US', show_all=False)
                print(f"✅ Recognized: '{text}'")
            except sr.UnknownValueError:
                print("⚠️ Google could not understand the audio")
                # Try without language specification
                print("🔄 Retrying without language constraint...")
                text = recognizer.recognize_google(audio)
                print(f"✅ Recognized (retry): '{text}'")
            
        # Cleanup
        os.remove(temp_file)
        return text
        
    except sr.UnknownValueError:
        print("⚠️ Could not understand audio - try speaking more clearly and closer to the mic")
        return None
    except sr.RequestError as e:
        print(f"❌ Could not request results from Google Speech API")
        print(f"   Error details: {e}")
        print("   Check your internet connection!")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ Google API returned invalid response (possible rate limit or connection issue)")
        print(f"   Error: {e}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    print("\n" + "="*80)
    print("🎤 NeuroKart Voice Assistant - MICROPHONE MODE")
    print("="*80)
    print("Speak naturally into your microphone!")
    print("Commands: 'exit' to quit\n")
    
    # Initialize agent
    agent = NeuroSiri()
    speak("Hello! I'm NeuroSiri. How can I help you today?")
    
    while True:
        try:
            # Record from microphone
            print("\n📢 Press ENTER to start recording (7 seconds)...")
            input()
            
            audio_data, sample_rate = record_audio(duration=7)
            
            # Convert to text
            print("🔄 Processing speech...")
            user_input = recognize_speech(audio_data, sample_rate)
            
            if not user_input:
                speak("Sorry, I didn't catch that. Please try again.")
                continue
            
            print(f"📝 You said: '{user_input}'")
            
            # Check for exit
            if user_input.lower() in ['exit', 'quit', 'bye', 'goodbye']:
                speak("Goodbye! Have a great day!")
                break
            
            # Process with agent
            print("🤔 Processing your request...")
            response = agent.process_command(user_input)
            print(f"\n💬 Response ({len(response)} chars):\n{response}\n")
            print("🎵 Starting to speak response...")
            speak(response)
            print("🎵 Finished speaking response")
            
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted by user")
            speak("Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            speak("Sorry, something went wrong.")

if __name__ == "__main__":
    main()

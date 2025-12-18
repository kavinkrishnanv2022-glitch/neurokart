import pyttsx3

engine = pyttsx3.init()
engine.setProperty('rate', 180)
engine.say("Testing speaker. Can you hear me?")
engine.runAndWait()
print("✅ Speech test complete")

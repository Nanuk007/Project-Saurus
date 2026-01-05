"""Quick microphone test"""
import speech_recognition as sr

print("🎤 Microphone Test")
print("=" * 50)
print("\nAvailable microphones:")
for i, name in enumerate(sr.Microphone.list_microphone_names()):
    if 'Microphone' in name:
        print(f"  {i}: {name}")

print("\n" + "=" * 50)
print("Speak NOW (you have 10 seconds)...")
print("=" * 50)

r = sr.Recognizer()
with sr.Microphone() as source:
    r.adjust_for_ambient_noise(source, duration=0.5)
    print("🎤 Listening...")
    try:
        audio = r.listen(source, timeout=10, phrase_time_limit=10)
        print("🔄 Processing...")
        text = r.recognize_google(audio)
        print(f"\n✅ You said: '{text}'")
    except sr.WaitTimeoutError:
        print("\n⏱️ Timeout - no speech detected")
    except sr.UnknownValueError:
        print("\n❓ Could not understand")
    except Exception as e:
        print(f"\n❌ Error: {e}")

print("\n" + "=" * 50)
print("Test complete!")

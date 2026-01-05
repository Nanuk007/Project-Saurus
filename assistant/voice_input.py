"""
Voice input (speech-to-text) using SpeechRecognition library.
"""

import speech_recognition as sr
from typing import Optional


def listen(timeout: int = 5, phrase_time_limit: int = 10, language: str = "en-US") -> Optional[str]:
    """
    Listen to the microphone and return transcribed text.
    
    Args:
        timeout: Seconds to wait for speech to start
        phrase_time_limit: Max seconds for a single phrase
        language: Language code (e.g., 'en-US')
    
    Returns:
        Transcribed text or None if recognition failed
    """
    recognizer = sr.Recognizer()
    
    # Adjust for ambient noise
    with sr.Microphone() as source:
        print("🎤 Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            print("🔄 Processing...")
            
            # Use Google's free speech recognition
            text = recognizer.recognize_google(audio, language=language)
            return text
            
        except sr.WaitTimeoutError:
            print("⏱️ No speech detected (timeout)")
            return None
        except sr.UnknownValueError:
            print("❓ Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"❌ Speech recognition error: {e}")
            return None


def listen_background(callback, phrase_time_limit: int = 10, language: str = "en-US"):
    """
    Start background listening (non-blocking).
    
    Args:
        callback: Function to call with transcribed text
        phrase_time_limit: Max seconds for a single phrase
        language: Language code
    
    Returns:
        StopListening function to stop background listening
    """
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()
    
    def audio_callback(recognizer_instance, audio):
        try:
            text = recognizer_instance.recognize_google(audio, language=language)
            callback(text)
        except sr.UnknownValueError:
            pass  # Ignore unrecognizable audio
        except sr.RequestError as e:
            print(f"❌ Speech recognition error: {e}")
    
    # Adjust for ambient noise
    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
    
    # Start background listening
    stop_listening = recognizer.listen_in_background(
        microphone, 
        audio_callback,
        phrase_time_limit=phrase_time_limit
    )
    
    return stop_listening


if __name__ == "__main__":
    # Test voice input
    print("Voice input test - say something:")
    result = listen()
    if result:
        print(f"You said: {result}")
    else:
        print("No speech recognized")

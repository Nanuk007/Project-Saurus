"""
Wake word detection for hands-free activation.
Uses simple keyword matching in continuous speech recognition.
"""

import speech_recognition as sr
from typing import Callable, Optional
import time


class WakeWordDetector:
    def __init__(self, wake_word: str = "hey saurus", sensitivity: float = 0.7):
        """
        Initialize wake word detector.
        
        Args:
            wake_word: The phrase to listen for (lowercase)
            sensitivity: Match sensitivity (0-1, not currently used but kept for future ML models)
        """
        self.wake_word = wake_word.lower()
        self.sensitivity = sensitivity
        self.recognizer = sr.Recognizer()
        self.running = False
        
    def contains_wake_word(self, text: str) -> bool:
        """Check if text contains the wake word."""
        return self.wake_word in text.lower()
        
    def listen_for_wake_word(self, callback: Callable, timeout: Optional[int] = None):
        """
        Continuously listen for the wake word.
        
        Args:
            callback: Function to call when wake word detected
            timeout: Optional timeout in seconds (None = infinite)
        """
        microphone = sr.Microphone()
        
        # Adjust for ambient noise
        with microphone as source:
            print("🔧 Adjusting for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        
        print(f"👂 Listening for '{self.wake_word}'...")
        print("(Say the wake word to activate)")
        
        def audio_callback(recognizer, audio):
            try:
                text = recognizer.recognize_google(audio)
                if self.contains_wake_word(text):
                    print(f"✅ Wake word detected: '{text}'")
                    callback()
            except sr.UnknownValueError:
                pass  # Ignore unrecognizable audio
            except sr.RequestError as e:
                print(f"❌ Speech recognition error: {e}")
        
        # Start background listening
        stop_listening = self.recognizer.listen_in_background(
            microphone,
            audio_callback,
            phrase_time_limit=5
        )
        
        self.running = True
        start_time = time.time()
        
        try:
            while self.running:
                if timeout and (time.time() - start_time) > timeout:
                    break
                time.sleep(0.1)
        finally:
            stop_listening(wait_for_stop=False)
            
    def stop(self):
        """Stop listening for wake word."""
        self.running = False


def listen_for_activation(wake_word: str = "hey saurus", on_activate: Callable = None):
    """
    Simple wake word listening function.
    
    Args:
        wake_word: The phrase to listen for
        on_activate: Callback function when activated
    
    Example:
        def handle_activation():
            print("Saurus activated!")
            
        listen_for_activation(on_activate=handle_activation)
    """
    detector = WakeWordDetector(wake_word)
    
    if on_activate is None:
        on_activate = lambda: print("🟢 Activated!")
    
    try:
        detector.listen_for_wake_word(on_activate)
    except KeyboardInterrupt:
        print("\n👋 Stopped listening")
        detector.stop()


if __name__ == "__main__":
    # Test wake word detection
    def on_wake():
        print("🤖 Saurus is listening!")
        print("(In a real app, this would start voice input)")
    
    print("Wake word detection test")
    print("Try saying: 'Hey Saurus'")
    listen_for_activation(wake_word="hey saurus", on_activate=on_wake)

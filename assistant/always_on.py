"""
Always-on mode with wake word detection.
Say "Hey Saurus" to activate, then speak your command.
"""

from assistant import wake_word, voice_input, chat, voice
from assistant.config import load_config
import sys


def start_always_on():
    """Start the always-on assistant with wake word detection."""
    cfg = load_config()
    
    print("🦖 Saurus Always-On Mode")
    print("=" * 50)
    print("Wake word: 'Hey Saurus'")
    print("Say it to activate, then speak your command")
    print("Press Ctrl+C to exit")
    print("=" * 50)
    
    def on_wake():
        """Handle wake word detection."""
        print("\n✅ Wake word detected!")
        
        # Acknowledge
        voice.speak("Yes?", engine=cfg.voice_engine, voice=cfg.voice_name, rate=cfg.voice_rate)
        
        # Listen for command
        print("🎤 Listening for your command...")
        command = voice_input.listen(
            timeout=cfg.voice_input_timeout,
            phrase_time_limit=cfg.voice_input_phrase_limit,
            language=cfg.voice_input_language
        )
        
        if command:
            print(f"You said: {command}")
            
            # Process command
            reply = chat.chat(command, cfg)
            print(f"{cfg.assistant_name}: {reply}")
            
            # Speak response
            voice.speak(reply, engine=cfg.voice_engine, voice=cfg.voice_name, rate=cfg.voice_rate, volume=cfg.voice_volume)
        else:
            print("❌ No command heard")
            
        print("\n👂 Listening for wake word again...")
    
    try:
        wake_word.listen_for_activation(
            wake_word="hey saurus",
            on_activate=on_wake
        )
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down Saurus")
        sys.exit(0)


if __name__ == "__main__":
    start_always_on()

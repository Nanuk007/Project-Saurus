# 🦖 Saurus - Upgrade Features Guide

## What's New

Saurus now has **10 major upgrades** that transform it into a fully-featured AI assistant!

### ✅ Completed Features

1. **🎤 Voice Input (Speech-to-Text)** - Talk to Saurus with your microphone
2. **👂 Wake Word Detection** - Say "Hey Saurus" to activate hands-free
3. **⏰ Reminders & Tasks** - Set time-based reminders with natural language
4. **📸 Screenshot & OCR** - Capture screen and extract text from images
5. **📋 Clipboard Monitor** - Track and search clipboard history
6. **📁 File Organizer** - Auto-organize Downloads and Desktop by file type
7. **🔊 Voice Output** - Natural male voice (already working!)

### 🚧 Pending Setup

8. **🧠 Ollama/Llama2** - Smarter AI brain (needs installation)
9. **💬 System Tray** - Always-on background mode (framework ready)

---

## 🎤 Voice Input

Talk to Saurus instead of typing!

### Commands

```bash
# Voice-to-voice conversation mode
python -m assistant.cli chat-voice

# Text chat with voice flag
python -m assistant.cli chat-live --voice
```

### How it works
- Listens to your microphone
- Converts speech to text using Google's speech recognition
- Saurus replies with voice enabled
- Hands-free conversation loop

### Configuration
Add to `.assistant/config.json`:
```json
{
  "enable_voice_input": true,
  "voice_input_timeout": 5,
  "voice_input_phrase_limit": 10,
  "voice_input_language": "en-US"
}
```

---

## 👂 Wake Word Detection

Activate Saurus hands-free by saying "Hey Saurus"!

### Usage Example

```python
from assistant import wake_word, voice_input, chat

def on_wake():
    print("🤖 Saurus activated!")
    # Listen for command
    command = voice_input.listen()
    if command:
        reply = chat.chat(command, config)
        print(f"Saurus: {reply}")

# Start listening
wake_word.listen_for_activation(
    wake_word="hey saurus",
    on_activate=on_wake
)
```

### Features
- Continuous background listening
- Low CPU usage
- Customizable wake word
- Works with any phrase

---

## ⏰ Reminders & Tasks

Set reminders with natural language!

### Commands

```bash
# Add a reminder
python -m assistant.cli remind "Check email" "in 30 minutes"
python -m assistant.cli remind "Meeting with team" "at 3pm"
python -m assistant.cli remind "Call mom" "tomorrow at 9am"

# List active reminders
python -m assistant.cli reminders

# Mark reminder as done
python -m assistant.cli reminder-done 1
```

### Supported Time Formats
- `in X minutes` - e.g., "in 30 minutes"
- `in X hours` - e.g., "in 2 hours"
- `at Xpm/am` - e.g., "at 3pm", "at 9am"
- `at HH:MM` - e.g., "at 14:30"

### Programmatic Usage

```python
from assistant.reminders import get_manager

mgr = get_manager()

# Add reminder
reminder = mgr.add("Take break", "in 1 hours")

# List active
for r in mgr.list_active():
    print(f"{r.text} - {r.time_str}")

# Background checking with notifications
def notify(reminder):
    print(f"⏰ REMINDER: {reminder.text}")

mgr.start_background_check(interval_seconds=60, callback=notify)
```

---

## 📸 Screenshot & OCR

Capture screen and extract text from images!

### Usage

```python
from assistant import screenshot

# Check if Tesseract is installed
if screenshot.is_tesseract_installed():
    print("✅ OCR ready!")
else:
    print("❌ Install Tesseract from:")
    print("https://github.com/UB-Mannheim/tesseract/wiki")

# Capture screen
img = screenshot.capture_screen("my_screenshot.png")

# Extract text from screenshot
text = screenshot.ocr_image(img)
print(text)

# Or do both at once
text, img = screenshot.capture_and_ocr("screenshot.png")

# Extract text from existing image
text = screenshot.ocr_file("document.png")
```

### Setup Required

**Install Tesseract OCR:**
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to default location: `C:\Program Files\Tesseract-OCR\`
3. Or update `TESSERACT_PATH` in `assistant/screenshot.py`

---

## 📋 Clipboard Monitor

Track everything you copy!

### Usage

```python
from assistant.clipboard import get_monitor

monitor = get_monitor()

# Get current clipboard
current = monitor.get_current()
print(f"Clipboard: {current}")

# Get recent history
for entry in monitor.get_history(10):
    print(f"{entry.text[:50]}...")

# Search clipboard history
results = monitor.search_history("python")

# Start background monitoring
monitor.start_monitoring()
# Now all copies are automatically saved!

# Stop monitoring
monitor.stop_monitoring()
```

### Features
- Automatic history saving (100 items max)
- Search through past copies
- JSON storage for persistence
- Handles text, URLs, code snippets
- Prevents duplicates

---

## 📁 File Organizer

Auto-organize messy folders!

### Usage

```python
from assistant.file_organizer import organize_downloads, organize_desktop

# Dry run (preview only)
result = organize_downloads(dry_run=True)

# Actually organize
result = organize_downloads(dry_run=False)

# Organize desktop
organize_desktop(dry_run=False)
```

### File Categories
- **Images**: jpg, png, gif, svg, etc.
- **Documents**: pdf, doc, txt, xlsx, etc.
- **Videos**: mp4, avi, mkv, etc.
- **Audio**: mp3, wav, flac, etc.
- **Archives**: zip, rar, 7z, etc.
- **Code**: py, js, html, json, etc.
- **Executables**: exe, msi, bat, etc.
- **Other**: Everything else

### Custom Organization

```python
from assistant.file_organizer import FileOrganizer

custom_types = {
    'Projects': ['.psd', '.ai', '.sketch'],
    'DataFiles': ['.csv', '.json', '.xml']
}

organizer = FileOrganizer("C:/MyFolder", file_types=custom_types)
organizer.organize(dry_run=False)
```

---

## 🧠 Installing Ollama/Llama2 (Smarter AI)

For smarter responses without using cloud APIs:

### Installation Steps

1. **Download Ollama for Windows**
   - Visit: https://ollama.ai/download
   - Download and run installer

2. **Download Llama2 model**
   ```bash
   ollama pull llama2
   ```

3. **Verify installation**
   ```bash
   ollama list
   ```

4. **Configure Saurus**
   Update `.assistant/config.json`:
   ```json
   {
     "model_provider": "auto",
     "local_model": "llama2",
     "local_ollama_url": "http://localhost:11434/api/chat"
   }
   ```

5. **Test**
   ```bash
   python -m assistant.cli chat "Hello Saurus!"
   ```

Now Saurus will use local Llama2 for smarter, privacy-focused responses!

---

## 🎯 Quick Start Guide

### 1. Voice Conversation
```bash
python -m assistant.cli chat-voice
```
Speak → Saurus listens → Saurus replies with voice

### 2. Set a Reminder
```bash
python -m assistant.cli remind "Stand up and stretch" "in 30 minutes"
```

### 3. Organize Downloads
```python
from assistant.file_organizer import organize_downloads
organize_downloads(dry_run=False)
```

### 4. Monitor Clipboard
```python
from assistant.clipboard import get_monitor
monitor = get_monitor()
monitor.start_monitoring()
```

### 5. Wake Word Mode (Coming Soon)
Combine wake word + voice input for fully hands-free:
```python
from assistant import wake_word, voice_input, chat, voice

def on_wake():
    voice.speak("Yes?")
    command = voice_input.listen()
    if command:
        reply = chat.chat(command, config)
        voice.speak(reply)

wake_word.listen_for_activation(on_activate=on_wake)
```

---

## 📝 Configuration Reference

Full `.assistant/config.json` with all new features:

```json
{
  "assistant_name": "Saurus",
  "enable_voice": true,
  "voice_engine": "edge",
  "voice_name": "en-US-GuyNeural",
  "voice_rate": 10,
  "voice_volume": 100,
  "enable_voice_input": true,
  "voice_input_timeout": 5,
  "voice_input_phrase_limit": 10,
  "voice_input_language": "en-US",
  "model_provider": "auto",
  "local_model": "llama2",
  "local_ollama_url": "http://localhost:11434/api/chat",
  "use_ai_brain": false,
  "allow_shell": true,
  "allow_file_write": true,
  "allow_http": true,
  "allow_chat": true
}
```

---

## 🎨 Integration Examples

### Full Voice Assistant Loop

```python
from assistant import chat, voice, voice_input
from assistant.config import load_config

cfg = load_config()

print("🎙️ Voice assistant ready!")
while True:
    # Listen
    user_text = voice_input.listen()
    if not user_text:
        continue
    
    print(f"You: {user_text}")
    
    # Process
    reply = chat.chat(user_text, cfg)
    print(f"Saurus: {reply}")
    
    # Speak
    voice.speak(reply, engine="edge", voice="en-US-GuyNeural", rate=10)
```

### Reminder with Voice Notification

```python
from assistant.reminders import get_manager
from assistant import voice

def notify_voice(reminder):
    message = f"Reminder: {reminder.text}"
    print(message)
    voice.speak(message)

mgr = get_manager()
mgr.start_background_check(callback=notify_voice)
```

### Smart Clipboard Search

```python
from assistant.clipboard import get_monitor

monitor = get_monitor()

# Search for Python code you copied earlier
python_snippets = monitor.search_history("def ", limit=20)

for entry in python_snippets:
    print(f"\n--- Copied at {entry.timestamp} ---")
    print(entry.text[:200])
```

---

## 🐛 Troubleshooting

### Voice Input Not Working
- Check microphone permissions
- Verify `SpeechRecognition` installed: `pip list | grep SpeechRecognition`
- Test microphone in Windows settings

### OCR Not Working
- Install Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
- Update `TESSERACT_PATH` in `assistant/screenshot.py`

### Ollama Connection Failed
- Check Ollama is running: `ollama list`
- Verify URL: `http://localhost:11434/api/chat`
- Restart Ollama service

### Wake Word Not Detecting
- Speak clearly and wait for "Listening..." message
- Reduce background noise
- Try different wake word

---

## 🚀 What's Next?

Planned features:
- **System Tray Integration** - Always-on background mode
- **Smart Home Control** - Control lights, thermostat
- **OpenRouter Integration** - Access to GPT-4, Claude, etc.
- **Custom Voice Models** - Train your own wake word
- **Multi-language Support** - Speak in any language

---

## 📚 Module Reference

- `assistant.voice` - Text-to-speech output
- `assistant.voice_input` - Speech-to-text input  
- `assistant.wake_word` - Wake word detection
- `assistant.reminders` - Task scheduling and reminders
- `assistant.screenshot` - Screen capture and OCR
- `assistant.clipboard` - Clipboard monitoring
- `assistant.file_organizer` - Automatic file organization
- `assistant.chat` - Chat coordination and AI brain
- `assistant.config` - Configuration management

Enjoy your upgraded Saurus! 🦖✨

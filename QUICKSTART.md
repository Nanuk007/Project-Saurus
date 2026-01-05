# 🚀 Saurus Quick Start Guide

## Instant Launch (Double-Click These!)

### 🎤 Voice Conversation Mode
**File:** `start_voice.bat`
- Talk to Saurus with your microphone
- Saurus responds with voice
- Press Ctrl+C to exit

### 👂 Always-On Mode (Wake Word)
**File:** `start_wake_word.bat`
- Say "Hey Saurus" to activate
- Then speak your command
- Hands-free operation!

### 🖥️ System Tray Mode
**File:** `start_tray.bat`
- Runs Saurus in background
- Right-click tray icon for menu
- Always accessible

---

## Command Line Quick Reference

```bash
# Voice conversation
python -m assistant.cli chat-voice

# Always-on wake word mode
python -m assistant.cli listen

# System tray mode
python -m assistant.cli tray

# Text chat (with voice reply)
python -m assistant.cli chat "Hello Saurus"

# Interactive chat
python -m assistant.cli chat-live

# Set reminder
python -m assistant.cli remind "Take a break" "in 30 minutes"

# List reminders
python -m assistant.cli reminders

# Organize Downloads
python -m assistant.cli organize downloads --dry-run
python -m assistant.cli organize downloads  # Actually move files

# Organize Desktop
python -m assistant.cli organize desktop
```

---

## 🔧 Ollama Setup (For Smarter AI)

### Install Ollama

1. **Restart PowerShell** (to pick up new PATH)
   ```powershell
   # Close and reopen PowerShell
   ```

2. **Verify installation**
   ```powershell
   ollama --version
   ```

3. **Download Llama2 model** (~4GB)
   ```powershell
   ollama pull llama2
   ```

4. **Test it**
   ```powershell
   ollama run llama2
   # Type: Hello! (then type /bye to exit)
   ```

5. **Use with Saurus**
   ```powershell
   python -m assistant.cli chat "Tell me about cybersecurity"
   ```
   Saurus will now use Llama2 for smarter responses!

### If Ollama Command Not Found

Close PowerShell and reopen it, OR manually add to PATH:
```powershell
$env:PATH += ";C:\Users\karaf\AppData\Local\Programs\Ollama"
```

---

## 🎯 First Time Setup Checklist

- [x] Python packages installed ✅
- [x] Voice output working (edge-tts) ✅
- [x] Voice input ready (SpeechRecognition) ✅
- [x] Knowledge base loaded (cybersecurity, cooking, biology) ✅
- [ ] Test voice conversation (`start_voice.bat`)
- [ ] Test reminders
- [ ] Install Ollama (optional but recommended)
- [ ] Install Tesseract OCR (optional, for screenshots)

---

## 💡 Cool Things to Try

### 1. Voice Conversation
```bash
# Double-click: start_voice.bat
# Say: "What is the CIA triad in cybersecurity?"
# Saurus will explain confidentiality, integrity, availability!
```

### 2. Set Multiple Reminders
```bash
python -m assistant.cli remind "Stand up and stretch" "in 30 minutes"
python -m assistant.cli remind "Lunch break" "at 12pm"
python -m assistant.cli remind "Check email" "in 2 hours"
python -m assistant.cli reminders  # See all
```

### 3. Organize Your Downloads
```bash
python -m assistant.cli organize downloads --dry-run  # Preview
python -m assistant.cli organize downloads  # Do it!
```

### 4. Always-On Wake Word
```bash
# Double-click: start_wake_word.bat
# Say: "Hey Saurus"
# Wait for "Yes?"
# Say: "What's the weather like?"
```

### 5. System Tray Mode
```bash
# Double-click: start_tray.bat
# Right-click the tray icon
# Choose "Start Voice Chat" or "Start Listening"
```

---

## 🐛 Troubleshooting

### Voice Input Not Working
**Problem:** No microphone access
**Solution:** 
1. Check Windows microphone permissions
2. Settings → Privacy → Microphone → Allow apps

### "Import could not be resolved" Errors in VS Code
**Problem:** VS Code doesn't see virtual environment
**Solution:** These are just VS Code warnings - packages ARE installed!
```powershell
pip list  # Verify packages installed
```
Or select Python interpreter: Ctrl+Shift+P → "Python: Select Interpreter" → Choose `.venv`

### Ollama Command Not Found
**Problem:** PATH not updated
**Solution:**
```powershell
# Close and reopen PowerShell
# OR manually:
$env:PATH += ";C:\Users\karaf\AppData\Local\Programs\Ollama"
ollama --version
```

### Wake Word Not Detecting
**Problem:** Background noise or unclear speech
**Solution:**
- Speak clearly: "Hey Saurus" (pause between words)
- Reduce background noise
- Make sure microphone is working

### No Voice Output
**Problem:** Audio not playing
**Solution:**
1. Check volume is up
2. Check default audio device in Windows
3. Verify edge-tts installed: `pip list | grep edge-tts`

---

## 📚 Learn More

- **Full Feature Guide:** See `UPGRADES.md`
- **AI Brain Setup:** See `AI_BRAIN_SETUP.md`
- **Main README:** See `README.md`

---

## 🎮 Advanced Usage

### Programmatic Control

```python
# Voice conversation loop
from assistant import voice_input, chat, voice
from assistant.config import load_config

cfg = load_config()

while True:
    user_text = voice_input.listen()
    if user_text:
        reply = chat.chat(user_text, cfg)
        voice.speak(reply, engine="edge", voice="en-US-GuyNeural")
```

### Custom File Organization

```python
from assistant.file_organizer import FileOrganizer

# Custom categories
custom_types = {
    'MyProjects': ['.psd', '.ai', '.fig'],
    'DataFiles': ['.csv', '.json', '.sqlite']
}

organizer = FileOrganizer("C:/MyFolder", file_types=custom_types)
organizer.organize(dry_run=False)
```

### Reminder with Voice Notification

```python
from assistant.reminders import get_manager
from assistant import voice

def notify_voice(reminder):
    msg = f"Reminder: {reminder.text}"
    voice.speak(msg, engine="edge", voice="en-US-GuyNeural")

mgr = get_manager()
mgr.start_background_check(callback=notify_voice)
```

---

## 🎉 You're All Set!

Saurus is ready to use! Try:

1. **Double-click `start_voice.bat`** for instant voice chat
2. **Set a reminder** to test the system
3. **Install Ollama** for smarter AI (optional)

Enjoy your AI assistant! 🦖✨

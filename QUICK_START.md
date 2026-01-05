# Quick Reference Card

## 🚀 First Time Setup

```powershell
# 1. Get key from https://console.anthropic.com
# 2. Set key
$env:ANTHROPIC_API_KEY = "sk-ant-..."

# 3. Initialize
python -m assistant.cli init --allow-all

# 4. Start chatting
python -m assistant.cli chat-live
```

## 💬 Common Commands

| Command | What it does |
|---------|-------------|
| `chat "question"` | Single question to Claude |
| `chat-live` | Interactive multi-turn chat |
| `knowledge-add "fact"` | Teach Claude something |
| `knowledge-list` | See what you taught |
| `memory-add "memory"` | Long-term memory |
| `memory-list` | Review memories |
| `shell "cmd"` | Run shell command (if enabled) |
| `file-read path` | Read a file |
| `file-write path --text "..."` | Write a file |
| `search "query"` | Web search |
| `status` | Check config |

## 🧠 What Claude Can Do (If Enabled)

```json
{
  "allow_shell": true,        // Run commands: dir, python, npm, etc.
  "allow_file_read": true,    // Read files
  "allow_file_write": true,   // Create/edit files
  "allow_http": true,         // Fetch URLs & search web
  "allow_chat": true          // Chat and remember
}
```

## 🎯 Practical Examples

```powershell
# Get Claude to help with code
python -m assistant.cli chat "Review this Python code for bugs: [paste code]"

# Analyze project
python -m assistant.cli chat "What's in the src folder? How are files organized?"

# Create files
python -m assistant.cli chat "Create a README.md for my project based on the code"

# Process data
python -m assistant.cli chat "Read data.csv and create a summary"

# Automation
python -m assistant.cli chat "Backup all .py files with today's date"

# Teaching
python -m assistant.cli chat-live
# Then: "I use Docker. Remember that for future advice"
```

## ⚙️ Configuration

Edit `.assistant/config.json`:

```json
{
  "use_ai_brain": true,                          // Use Claude
  "claude_model": "claude-3-5-sonnet-20241022",  // Latest
  "claude_max_tokens": 2048,                     // Response length
  "claude_temperature": 0.7,                     // 0=strict, 1=creative
  "allow_shell": true,
  "allow_file_write": true,
  "allow_file_read": true,
  "allow_http": true,
  "allow_chat": true,
  "assistant_name": "Saurus",
  "workdir": "."                                 // File operations limited to this
}
```

## 📁 Important Files/Folders

```
.assistant/
  ├─ config.json           ← Your settings
  ├─ api_keys.json         ← API keys (KEEP SECRET!)
  ├─ history.jsonl         ← Conversation history
  ├─ knowledge.jsonl       ← Teachings
  └─ memory_long.jsonl     ← Long-term memory

assistant/
  ├─ ai_brain.py          ← NEW! Claude brain
  ├─ chat.py              ← Chat handler
  ├─ cli.py               ← Command line
  ├─ actions.py           ← Execute actions
  └─ config.py            ← Configuration
```

## 🔑 API Key Options

**Option 1: Environment Variable (Best)**
```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
```

**Option 2: API Keys File**
```json
{
  "anthropic": {
    "api_key": "sk-ant-..."
  }
}
```

## 🔍 Debugging

```powershell
# Check config
python -m assistant.cli status

# View history
cat .\.assistant\history.jsonl

# View knowledge
python -m assistant.cli knowledge-list

# Clear history
rm .\.assistant\history.jsonl

# Test shell
python -m assistant.cli shell "dir"

# Test file read
python -m assistant.cli file-read README.md
```

## 💰 Costs (Approximate)

| Model | Input | Output |
|-------|-------|--------|
| Claude 3.5 Sonnet | $0.003/1K tokens | $0.015/1K tokens |
| Typical chat | 500-2000 tokens input | 500-2000 tokens output |
| Typical cost | $0.002-0.006 | $0.01-0.03 |

**Total: ~$0.01-0.05 per conversation**

## 🛡️ Security Checklist

- [ ] API key in environment or `.assistant/api_keys.json` (NOT git)
- [ ] `.gitignore` includes `.assistant/api_keys.json`
- [ ] `workdir` doesn't escape to sensitive dirs
- [ ] Review `allow_*` permissions - enable only needed
- [ ] Check `.assistant/http.log` for sensitive data leaks

## 📚 Documentation Files

- `README.md` - Project overview & features
- `AI_BRAIN_SETUP.md` - Detailed Claude setup
- `EXAMPLES.md` - Real-world usage examples
- `INTEGRATION_SUMMARY.md` - What was added
- This file - Quick reference

## 🆘 Common Issues

| Problem | Solution |
|---------|----------|
| "ANTHROPIC_API_KEY not set" | Set env var: `$env:ANTHROPIC_API_KEY = "..."`|
| "Tool execution failed" | Check `allow_*` permissions in config |
| "No response" | Check internet, verify API key valid |
| "Rate limited" | Wait a minute, check usage at console.anthropic.com |
| "Want OpenAI instead" | Set `"use_ai_brain": false` in config |

## 🚀 Pro Tips

✅ Use `knowledge-add` to teach Claude project-specific rules  
✅ Use `memory-add` to build long-term assistant capabilities  
✅ Start with `chat-live` to explore interactively  
✅ Check `.assistant/http.log` to monitor API calls  
✅ Set `claude_temperature: 0.3` for deterministic code  
✅ Set `claude_temperature: 0.9` for creative writing  
✅ Monitor token usage to control costs  

## 📖 Learn More

- Full setup: See `AI_BRAIN_SETUP.md`
- Examples: See `EXAMPLES.md`
- What changed: See `INTEGRATION_SUMMARY.md`
- Claude docs: https://docs.anthropic.com

---

**You're all set! Try `python -m assistant.cli chat-live` now! 🎉**

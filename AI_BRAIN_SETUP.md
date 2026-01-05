# Setup Guide for AI Brain Integration

## Quick Start with Claude AI

This project now features an integrated **Claude AI Brain** that acts as the intelligent reasoning engine. Claude can execute commands, read/write files, and make decisions.

### 1. Get a Claude API Key

1. Go to [https://console.anthropic.com](https://console.anthropic.com)
2. Sign up or log in
3. Create a new API key under "API Keys"
4. Copy your API key

### 2. Configure the API Key

You have two options:

**Option A: Environment Variable (Recommended)**
```powershell
$env:ANTHROPIC_API_KEY = "your-api-key-here"
python -m assistant.cli init --allow-all
```

**Option B: API Keys File**
Create `.assistant/api_keys.json`:
```json
{
  "anthropic": {
    "api_key": "your-api-key-here"
  }
}
```

Then initialize:
```powershell
python -m assistant.cli init --allow-all
```

### 3. Initialize and Start Chatting

```powershell
# Initialize configuration
python -m assistant.cli init --allow-all

# Check status
python -m assistant.cli status

# Start interactive chat with AI brain
python -m assistant.cli chat-live
```

## Features

The AI Brain enables:

✅ **Intelligent Reasoning** - Claude thinks through problems step-by-step  
✅ **Tool Use** - Claude can execute shell commands, read/write files, fetch URLs  
✅ **Persistent Memory** - Remembers conversations and custom knowledge  
✅ **Safe Execution** - Asks for confirmation before risky actions  
✅ **Fallback Support** - Falls back to OpenAI/Local if Claude unavailable

## Configuration

Edit `.assistant/config.json` to customize:

```json
{
  "use_ai_brain": true,                      // Enable Claude AI
  "claude_model": "claude-3-5-sonnet-20241022",
  "claude_max_tokens": 2048,
  "claude_temperature": 0.7,
  "allow_shell": true,                       // Let Claude run commands
  "allow_file_write": true,                  // Let Claude create/edit files
  "allow_file_read": true,
  "allow_http": true,
  "allow_chat": true,
  "assistant_name": "Saurus"
}
```

## Example Commands

```powershell
# Chat with the AI brain
python -m assistant.cli chat "What files are in the current directory?"

# Interactive chat mode
python -m assistant.cli chat-live

# Add knowledge the AI should remember
python -m assistant.cli knowledge-add "I prefer Python for scripting"

# Store long-term memory
python -m assistant.cli memory-add "User goal: Learn machine learning"

# Search the web (if enabled)
python -m assistant.cli search "latest AI news" --limit 5
```

## Troubleshooting

**Error: "ANTHROPIC_API_KEY not set"**
- Set your API key via environment variable: `$env:ANTHROPIC_API_KEY = "..."`
- Or add it to `.assistant/api_keys.json`

**Claude API errors**
- Check your API key is valid at https://console.anthropic.com
- Ensure you have credits/subscription active
- Check internet connection

**Fallback to OpenAI**
- If Claude unavailable, system falls back to OpenAI (if configured)
- Set `use_ai_brain: false` in config to disable Claude entirely

## Costs

- Claude API charges per token (input and output)
- Typical conversation: 1000-5000 tokens (~$0.01-0.05)
- See https://www.anthropic.com/pricing for current rates

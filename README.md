# Terminal Assistant with Claude AI Brain

A terminal-based AI assistant with intelligent reasoning, powered by Claude. Everything is pure Python standard library (except Claude API calls).

**🧠 New: AI Brain Integration** — Claude acts as your assistant's intelligent core, capable of executing shell commands, reading/writing files, and making autonomous decisions.

**🎤 New: Voice & Advanced Features** — Voice input/output, wake word detection, reminders, OCR, clipboard monitoring, and more! See [UPGRADES.md](UPGRADES.md) for details.

## Quick Start (with AI Brain)

1. **Get a Claude API key** from [console.anthropic.com](https://console.anthropic.com)
2. **Set your API key**:
   ```powershell
   $env:ANTHROPIC_API_KEY = "sk-ant-your-key-here"
   ```
3. **Initialize and chat**:
   ```powershell
   python -m assistant.cli init --allow-all
   python -m assistant.cli chat-live
   ```

Done! Claude now powers your assistant. See [AI_BRAIN_SETUP.md](AI_BRAIN_SETUP.md) for detailed setup.

## Voice Features

**🚀 Quick Launch (Double-Click):**
- `start_voice.bat` - Voice conversation mode
- `start_wake_word.bat` - Always-on with "Hey Saurus" wake word
- `start_tray.bat` - System tray background mode

**Voice-to-voice conversation:**
```powershell
python -m assistant.cli chat-voice
```

**Always-on wake word mode:**
```powershell
python -m assistant.cli listen
```

**System tray mode:**
```powershell
python -m assistant.cli tray
```

**Text chat with voice output:**
```powershell
python -m assistant.cli chat-live --voice
python -m assistant.cli chat "Hello!" --speak
```

**📖 Full guide:** See [QUICKSTART.md](QUICKSTART.md) for quick setup and [UPGRADES.md](UPGRADES.md) for all features!

## Command Overview

**Chat & Voice:**
- `chat <message>` — Send a message. Claude thinks and acts autonomously.
- `chat-live` — Interactive chat loop with colored names.
- `chat-voice` — 🎤 Voice-to-voice conversation mode.
- `listen` — 👂 Always-on mode with "Hey Saurus" wake word.
- `tray` — 🖥️ Run in system tray (background mode).

**Knowledge & Memory:**
- `knowledge-add <text>` — Teach Claude facts to remember.
- `knowledge-list` — View stored knowledge.
- `memory-add <text>` — Store long-term memories.
- `memory-list` — List long-term memory.

**Productivity:**
- `remind <text> <when>` — ⏰ Set a reminder (e.g., "in 30 minutes", "at 3pm").
- `reminders` — List active reminders.
- `reminder-done <id>` — Mark reminder as complete.
- `organize <downloads|desktop>` — 📁 Auto-organize files by type.

**System Actions** (Claude can execute these if allowed):
- `shell <command>` — Run shell commands (requires `allow_shell`).
- `file-write <path> --text "..."` — Create/edit files (requires `allow_file_write`).
- `file-read <path>` — Read files (requires `allow_file_read`).
- `http-fetch <url>` — Fetch URLs with safety checks (requires `allow_http`).

**Other:**
- `init` — Initialize config (add `--allow-all` to enable everything).
- `status` — Show current config and permissions.
- `search <query>` — Web search (requires `allow_http`).
- `trade-paper <symbol> <side> <qty>` — Alpaca paper trading.

## Configuration

Edit `.assistant/config.json` to customize:

```json
{
  "use_ai_brain": true,
  "claude_model": "claude-3-5-sonnet-20241022",
  "claude_max_tokens": 2048,
  "claude_temperature": 0.7,
  "allow_shell": true,
  "allow_file_write": true,
  "allow_file_read": true,
  "allow_http": true,
  "allow_chat": true,
  "assistant_name": "Saurus",
  "history_path": ".assistant/history.jsonl",
  "max_history_messages": 30,
  "short_history_messages": 30,
  "knowledge_path": ".assistant/knowledge.jsonl",
  "max_knowledge_items": 10,
  "memory_long_path": ".assistant/memory_long.jsonl",
  "max_memory_long": 10000,
  "workdir": ".",
  "search_provider": "brave",
  "https_only": true,
  "allow_ip_urls": false,
  "allow_non_default_ports": false,
  "domain_allowlist": [],
  "max_body_bytes": 524288,
  "request_timeout": 10.0,
  "api_keys_path": ".assistant/api_keys.json",
  "model": "gpt-4o-mini",
  "model_provider": "openai"
}
```

**Key settings:**
- `use_ai_brain`: Enable Claude AI (default: true).
- `allow_*`: Control what Claude can do.
- `workdir`: Base directory for file operations.
- `model_provider`: "openai", "local", or "auto" (fallback if Claude fails).

## How the AI Brain Works

Claude runs a **Think-and-Act loop**:

1. **Think** — Receives your message with context (history, knowledge, memory)
2. **Decide** — Claude decides if it needs to use tools (shell, file ops, HTTP)
3. **Act** — Execute tools with safety checks and permission gates
4. **Respond** — Return intelligent, context-aware answers

### Architecture

- **`ai_brain.py`** — Main reasoning engine with tool handling
- **`chat.py`** — Integrates Claude with history/memory management
- **`config.py`** — Configuration (permissions, model settings)
- **`actions.py`** — Actual system operations (shell, files, HTTP)
- **`cli.py`** — Command-line interface

### Tool Use

Claude can request to use these tools:
- `execute_shell` — Run shell commands
- `read_file` — Read file contents
- `write_file` — Create/modify files
- `fetch_url` — Fetch web content

Each tool is **gated by permissions** and **sandboxed to `workdir`**.

## Extending

**Add a new AI-executable tool:**

1. Add permission flag in `config.py` (e.g., `allow_my_action`)
2. Add tool definition in `ai_brain.py` → `build_tool_definitions()`
3. Add execution logic in `ai_brain.py` → `_execute_tool()`
4. (Optional) Add CLI command in `cli.py`

**Example:** To let Claude control smart lights:
```python
# config.py
allow_smart_lights: bool = False

# ai_brain.py - add to build_tool_definitions()
{"name": "toggle_light", "description": "Turn light on/off", ...}

# ai_brain.py - add to _execute_tool()
elif tool_name == "toggle_light":
    from . import smart_home
    return smart_home.toggle(tool_input.get("light_id"), cfg)
```

## Legacy Mode (Without Claude)

Set `"use_ai_brain": false` in config to use OpenAI or local models instead:
- Falls back to OpenAI (`gpt-4o-mini`) if `OPENAI_API_KEY` is set
- Falls back to local Ollama if running on `localhost:11434`
- Falls back to a stub reply if nothing is configured

## Safety & Permissions

- **Permissions default to OFF** — Enable only what you need
- **Sandboxed execution** — File ops limited to `workdir`, no path escaping
- **HTTPS-only by default** — HTTP requests blocked unless explicitly allowed
- **Logging** — HTTP requests logged to `.assistant/http.log`
- **Confirmation** — Claude asks before risky operations

## Extending the Project

- Add new actions in `assistant/actions.py` and expose them in `assistant/cli.py`
- For stock trading or hardware control, add modules that wrap APIs/drivers with permission gates
- Use `knowledge-add` to teach Claude domain-specific facts
- Use `memory-add` for multi-session learning
- Web search uses Brave by default; set `BRAVE_API_KEY` in `.assistant/api_keys.json`
- API keys: copy [.assistant/api_keys.example.json](.assistant/api_keys.example.json) to `.assistant/api_keys.json` and fill in keys. Prefer environment variables for security.
- Trading via Alpaca: set `ALPACA_KEY`/`ALPACA_SECRET`, runs in paper (dry-run) mode by default

## Further Reading

- **AI Brain Setup:** See [AI_BRAIN_SETUP.md](AI_BRAIN_SETUP.md) for detailed installation and troubleshooting
- **Claude Documentation:** https://docs.anthropic.com
- **Anthropic API:** https://console.anthropic.com

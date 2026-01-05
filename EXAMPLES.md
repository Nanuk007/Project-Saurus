# AI Brain Usage Examples

Real-world examples of what your intelligent assistant can now do.

## Setup (First Time)

```powershell
# 1. Get Claude API key from https://console.anthropic.com

# 2. Set API key
$env:ANTHROPIC_API_KEY = "sk-ant-your-key-here"

# 3. Initialize with full permissions
python -m assistant.cli init --allow-all

# 4. Verify config
python -m assistant.cli status
```

## Example 1: Project Analysis

```powershell
python -m assistant.cli chat "What files are in the src directory and what do they do?"
```

**What Claude does:**
1. Thinks about the question
2. Decides to read files
3. Executes `read_file` for relevant files
4. Analyzes and summarizes for you

**Output:**
```
Saurus: I found the following files in src:
- main.py: Entry point for the application
- utils.py: Helper functions for common tasks
- config.py: Configuration management
...
```

## Example 2: Automated Task

```powershell
python -m assistant.cli chat "Create a backup of config.py with today's date in notes folder"
```

**Claude will:**
1. Read `config.py`
2. Create timestamped copy in `notes/`
3. Confirm the action

**Result:**
```
Saurus: Done! Created notes/config_2025-01-03.py with backup of your config.
```

## Example 3: Interactive Problem Solving

```powershell
python -m assistant.cli chat-live
```

Then in the chat:

```
You: How do I list all Python files?
Saurus: I can help with that. Let me run a search command.
[Claude executes: dir *.py]
Saurus: Found these Python files: main.py, utils.py, test.py, ...

You: Run the test file
Saurus: I'll execute python test.py for you.
[Claude executes the command]
Saurus: Tests completed with exit code 0. All tests passed!
```

## Example 4: Knowledge Base Teaching

```powershell
# Teach Claude about your project
python -m assistant.cli knowledge-add "This is a Python terminal assistant for system automation"
python -m assistant.cli knowledge-add "Main entry point is assistant/cli.py"
python -m assistant.cli knowledge-add "API keys go in .assistant/api_keys.json"

# Now ask Claude
python -m assistant.cli chat "How should I set up API keys?"
```

**Output:**
```
Saurus: Based on what you taught me, API keys should go in 
.assistant/api_keys.json. Here's the template:
...
```

## Example 5: Web Research + Local Action

```powershell
# Enable HTTP first
python -m assistant.cli chat "Search for 'Python async patterns' and save top 3 results to notes/research.txt"
```

**Claude will:**
1. Search the web for "Python async patterns"
2. Get top results
3. Write them to `notes/research.txt`
4. Confirm

## Example 6: Long-term Memory

```powershell
# Remember important context
python -m assistant.cli memory-add "User prefers concise code"
python -m assistant.cli memory-add "Project uses Python 3.10+"
python -m assistant.cli memory-add "SQL database is PostgreSQL"

# Claude remembers across sessions
python -m assistant.cli chat "How should I structure the database code?"
```

Claude will consider your preferences and tech stack.

## Example 7: File Processing Pipeline

```powershell
python -m assistant.cli chat "
1. List all .txt files in notes/
2. Read each one
3. Create a summary.md combining all summaries
4. Save to output.md
"
```

**Claude will:**
1. List files
2. Read each
3. Summarize
4. Combine
5. Write result

Perfect for data processing!

## Example 8: Configuration Management

```powershell
python -m assistant.cli chat "Show me the current config and suggest optimizations"
```

Claude reads `.assistant/config.json`, analyzes it, and makes recommendations.

## Example 9: Multi-turn Conversation

```powershell
python -m assistant.cli chat-live

You: Analyze my project structure
Saurus: [Reads files, provides analysis]

You: Based on that, create a TODO for refactoring
Saurus: [Creates notes/TODO.md with suggestions]

You: What would be the hardest part?
Saurus: [Considers previous context, answers intelligently]

You: Help me with the first task
Saurus: [Provides step-by-step guidance]
```

## Example 10: Debugging Assistance

```powershell
python -m assistant.cli chat "
I'm getting an error: 'module not found: requests'
Can you:
1. Check what packages are installed
2. Create a requirements.txt
3. Show me how to install missing ones
"
```

Claude will:
1. Run `pip list` or similar
2. Create/update `requirements.txt`
3. Show install commands

## Advanced: Teach Claude Your Own Rules

```powershell
# Create a knowledge file
echo "Always ask for confirmation before modifying existing files" | python -m assistant.cli knowledge-add
echo "Use f-strings instead of format() in Python code" | python -m assistant.cli knowledge-add
echo "Always include docstrings in functions" | python -m assistant.cli knowledge-add

# Now Claude follows your coding standards
python -m assistant.cli chat "Create a Python function to parse CSV files"
```

Claude will:
- Create functions with docstrings
- Use f-strings
- Ask before modifying files
- Follow all your taught rules

## Tips & Tricks

**💡 Clear history if needed:**
```powershell
# Delete .assistant/history.jsonl to start fresh
rm .\.assistant\history.jsonl
```

**💡 Review conversation:**
```powershell
# View the history file
type .\.assistant\history.jsonl | ConvertFrom-Json | Format-Table
```

**💡 Control Claude's behavior:**
```json
{
  "claude_temperature": 0.3  // More deterministic (0-1, lower = stricter)
}
```

**💡 Increase context:**
```json
{
  "max_history_messages": 50,      // More conversation context
  "claude_max_tokens": 4096        // Longer responses
}
```

**💡 Monitor costs:**
- Input tokens: ~$0.003 per 1K tokens
- Output tokens: ~$0.015 per 1K tokens
- Typical chat: 1000-3000 tokens = $0.01-0.05

## Troubleshooting

**"ANTHROPIC_API_KEY not set"**
```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
# Or add to .assistant/api_keys.json
```

**"Tool execution failed"**
- Check if `allow_shell`, `allow_file_write`, etc. are true in config
- Check workdir permissions

**"Claude not responding"**
- Check internet connection
- Verify API key is valid at https://console.anthropic.com
- Check if you have API credits

**Want to use OpenAI instead:**
```json
{
  "use_ai_brain": false,
  "model_provider": "openai"
}
```

---

**Start small, build up! Begin with `python -m assistant.cli chat-live` and explore.**

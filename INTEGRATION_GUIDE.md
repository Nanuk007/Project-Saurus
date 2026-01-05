# Integration Guide - Activating Enhanced Intelligence

## Quick Integration Steps

### Step 1: Verify the files are in place
The new intelligence files should be in `assistant/`:
- ✓ `memory_system.py` - Persistent learning
- ✓ `reasoning.py` - Chain-of-thought thinking  
- ✓ `code_generator.py` - Code generation + safety
- ✓ `ai_brain_v2.py` - Enhanced brain core
- ✓ `advanced_cli.py` - CLI commands

### Step 2: Update existing files (if needed)

**Option A: Keep existing `ai_brain.py` (recommended for backward compatibility)**
- Existing code continues to work
- New features available via `ai_brain_v2` and `advanced_cli`
- No breaking changes

**Option B: Migrate to enhanced system (advanced users)**
```python
# In chat.py or cli.py, change imports from:
from . import ai_brain

# To:
from . import ai_brain_v2
# Use: ai_brain_v2.think_and_act(...) instead of ai_brain.think_and_act(...)
```

### Step 3: Test the new commands

**Test Deep Reasoning:**
```bash
python -m assistant.cli think-deep "What's the best way to learn programming?"
```

**Test Code Generation:**
```bash
python -m assistant.cli generate-code "Create a simple counter in JavaScript"
```

**Test Memory:**
```bash
python -m assistant.cli learn-fact "Test fact for learning"
python -m assistant.cli memory-list
```

If these work, you're good!

## Configuration (Optional but Recommended)

Edit `.assistant/config.json` to optimize for your use case:

```json
{
  "use_ai_brain": true,
  "claude_model": "claude-3-5-sonnet-20241022",
  "claude_max_tokens": 2048,
  "claude_temperature": 0.7,
  "allow_shell": true,
  "allow_file_write": true,
  "allow_file_read": true,
  "allow_http": true
}
```

**Advanced tweaks:**
- `claude_max_tokens`: Lower = faster but less detailed (min: 512)
- `claude_temperature`: Lower = more focused (0.0-0.3), Higher = more creative (0.7-1.0)
- Permissions: Set only what you need to true

## Using Enhanced Intelligence in Your Code

### Example 1: In chat.py or your scripts
```python
from .ai_brain_v2 import EnhancedAIBrain
from .config import AssistantConfig

# Initialize
cfg = AssistantConfig()
brain = EnhancedAIBrain(cfg)

# Use advanced features
result = brain.generate_code("Create REST API", "python", "for microservices")
print(result["code"])

# Or deep reasoning
reasoning = brain.think_deeply("How to scale a database?")
print(reasoning)

# Or plan a task
plan = brain.plan_task("Implement OAuth2 integration", 5)
for step in plan["steps"]:
    print(f"{step['number']}: {step['title']}")
```

### Example 2: Using Advanced CLI in your scripts
```python
from .advanced_cli import AdvancedCLI
from .config import AssistantConfig

cfg = AssistantConfig()
cli = AdvancedCLI(cfg)

# Generate code
code_result = cli.cmd_generate_code("Web scraper", "python")
print(code_result)

# Or plan tasks
plan = cli.cmd_plan_task("Build microservices", 6)
print(plan)

# Or manage memory
cli.cmd_learn_fact("Important fact", "general")
summary = cli.cmd_memory_summary()
print(summary)
```

### Example 3: Memory persistence across sessions
```python
from .memory_system import MemorySystem

# In session 1
memory = MemorySystem(".assistant/memory.db")
memory.add_fact("PostgreSQL is primary database", "tech")

# In session 2 (later)
memory2 = MemorySystem(".assistant/memory.db")
facts = memory2.get_all_facts("tech")
print(facts)  # Will show the fact from session 1!
```

## CLI Command Integration

If you want to add these to your existing CLI system, update your main `cli.py`:

```python
from .advanced_cli import AdvancedCLI
from .config import AssistantConfig

def main():
    cfg = AssistantConfig()
    cli = AdvancedCLI(cfg)
    
    # Add to your command dispatcher:
    commands = {
        # ... existing commands ...
        "think-deep": lambda args: print(cli.cmd_think_deep(args)),
        "plan-task": lambda args: print(cli.cmd_plan_task(args)),
        "generate-code": lambda args: print(cli.cmd_generate_code(args)),
        "learn-fact": lambda args: print(cli.cmd_learn_fact(args)),
        "memory-list": lambda args: print(cli.cmd_memory_list()),
        "memory-summary": lambda args: print(cli.cmd_memory_summary()),
        # ... etc
    }
```

## Database Management

### Default location:
`.assistant/memory.db`

### Backup your memory:
```bash
python -m assistant.cli memory-export .assistant/memory_backup.json
```

### Restore from backup:
```bash
# Delete old database
rm .assistant/memory.db

# Recreate (it will re-initialize)
python -m assistant.cli memory-summary
```

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'memory_system'"
**Solution:** Make sure all new files are in `assistant/` directory alongside `__init__.py`

### Issue: "ANTHROPIC_API_KEY not set"
**Solution:** 
```bash
$env:ANTHROPIC_API_KEY = "sk-ant-your-key-here"
```

### Issue: Memory/reasoning too slow
**Solution:** Reduce `claude_max_tokens` in config (512-1024 for faster responses)

### Issue: Code generation blocked
**Solution:** Check warnings/violations in output, or override with `--allow-unsafe`

## Performance Optimization

### For speed:
```json
{
  "claude_max_tokens": 1024,
  "claude_temperature": 0.3
}
```

### For quality:
```json
{
  "claude_max_tokens": 2048,
  "claude_temperature": 0.7
}
```

### For learning-focused:
```json
{
  "claude_max_tokens": 1500,
  "claude_temperature": 0.6
}
```

## Feature Priority (What to use first)

1. **Start with:** `think-deep` and `plan-task`
   - Safest, no execution risk
   - Great for planning

2. **Then add:** `learn-fact` and `memory-summary`  
   - Builds knowledge over time
   - No risk, pure learning

3. **Then try:** `generate-code`
   - Start with simple requests
   - Review output before using
   - Build confidence

4. **Finally:** Full `chat-live` with all features
   - By now you'll know the system
   - Memory will be trained on your preferences

## Testing Checklist

Before fully deploying, verify:

- [ ] All new .py files in `assistant/` directory
- [ ] `python -m assistant.cli think-deep "test"` works
- [ ] `python -m assistant.cli generate-code "test"` works
- [ ] `python -m assistant.cli learn-fact "test"` works
- [ ] `.assistant/memory.db` created successfully
- [ ] Config allows needed features (check `config.json`)
- [ ] API key set and working
- [ ] Code review feature working
- [ ] Memory export working

## Architecture Diagram

```
assistant/
├── __init__.py
├── config.py                 (existing)
├── ai_brain.py              (existing - keep for compatibility)
├── ai_brain_v2.py           (NEW - enhanced brain)
├── memory_system.py         (NEW - learning engine)
├── reasoning.py             (NEW - chain-of-thought)
├── code_generator.py        (NEW - code generation)
├── advanced_cli.py          (NEW - CLI commands)
├── chat.py                  (existing)
├── cli.py                   (existing)
├── actions.py               (existing)
└── ... (other existing files)

.assistant/
├── config.json              (your configuration)
├── memory.db               (NEW - persistent learning)
├── history.jsonl           (existing)
└── ... (other existing files)
```

## Updating Existing Code (if desired)

### Option 1: Add new commands alongside existing
```python
# In cli.py

# Import both
from . import ai_brain  # existing
from . import ai_brain_v2  # new
from .advanced_cli import AdvancedCLI  # new

# Add new commands
if command == "think-deep":
    cli = AdvancedCLI(cfg)
    print(cli.cmd_think_deep(args))
    
# Keep existing commands working
elif command == "chat":
    # existing chat code still works
```

### Option 2: Migrate fully to new system
```python
# In cli.py, replace all:
from . import ai_brain
# With:
from . import ai_brain_v2 as ai_brain

# Most APIs are the same, with enhancements
```

## Support & Debugging

### Enable detailed logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Now run commands - you'll see detailed output
```

### Test individual components:
```python
# Test memory
from .memory_system import MemorySystem
memory = MemorySystem()
memory.add_fact("Test")
print(memory.get_all_facts())

# Test reasoning
from .reasoning import AdvancedReasoner
reasoner = AdvancedReasoner(memory, cfg)
chain = reasoner.decompose_problem("Test problem")
print(chain.get_chain_summary())

# Test code generation
from .code_generator import CodeGenerator
gen = CodeGenerator(cfg)
result = gen.generate("Create function", "python")
print(result)
```

## Next Steps

1. **Copy the 5 new files** to `assistant/`
2. **Test each command** with the checklist above
3. **Start with `think-deep`** and `plan-task`
4. **Build memory** with `learn-fact`
5. **Integrate into your workflow** as you get comfortable
6. **Use `generate-code` for complex tasks**

Your Saurus is ready for the upgrade! 🦖✨

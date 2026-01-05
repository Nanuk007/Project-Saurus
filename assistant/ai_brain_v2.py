"""
Enhanced AI Brain Module v2 - Advanced reasoning, persistent memory, and code generation
Integrates Claude AI with chain-of-thought reasoning, learning, and intelligent decision-making
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

from .config import AssistantConfig
from .keys import load_keys
from .memory_system import MemorySystem
from .reasoning import AdvancedReasoner
from .code_generator import CodeGenerator, CodeReviewer


class AIBrainError(RuntimeError):
    """Raised when AI brain operations fail"""
    pass


class EnhancedAIBrain:
    """
    Next-generation AI brain with:
    - Chain-of-thought reasoning
    - Persistent learning and memory
    - Advanced code generation
    - Self-improvement and error recovery
    - Multi-step task planning
    """

    def __init__(self, cfg: AssistantConfig):
        self.cfg = cfg
        self.memory = MemorySystem()
        self.reasoner = AdvancedReasoner(self.memory, cfg)
        self.code_generator = CodeGenerator(cfg)
        self.code_reviewer = CodeReviewer()

    def think_deeply(self, problem: str, use_reasoning: bool = True) -> str:
        """
        Deeply think about a problem using chain-of-thought reasoning.
        Returns reasoning chain and solution.
        """
        if use_reasoning:
            chain = self.reasoner.decompose_problem(problem)
            # Generate options
            options = self.reasoner.generate_options(problem)
            for option in options:
                evaluation = self.reasoner.evaluate_option(option, ["safety", "effectiveness"])
                chain.add_step(
                    step_type="evaluation",
                    content=option,
                    reasoning=f"Score: {evaluation['average_score']:.2f}",
                    confidence=evaluation["average_score"]
                )
        return self.reasoner.get_reasoning_context()

    def learn_from_interaction(self, user_input: str, response: str, successful: bool = True) -> None:
        """
        Learn from interactions - store successful patterns and error recovery strategies.
        """
        self.memory.add_to_short_term({"role": "user", "content": user_input})
        self.memory.add_to_short_term({"role": "assistant", "content": response})
        
        # Extract facts from successful interactions
        if successful and len(response) > 20:
            if "found that" in response.lower() or "discovered" in response.lower():
                self.memory.add_fact(response[:100], "interaction", 0.8)

    def generate_code(
        self,
        prompt: str,
        language: str = "python",
        context: str = "",
        review: bool = True
    ) -> Dict[str, Any]:
        """
        Generate code with safety validation and optional review.
        Works for ANY legitimate programming task.
        """
        result = self.code_generator.generate(prompt, language, context)

        if review:
            code = result.get("code", "")
            if code:
                review_result = self.code_reviewer.review(code, language)
                result["review"] = review_result

        # Store in memory
        if result.get("code"):
            self.code_generator.add_to_history(prompt, result["code"], language)

        return result

    def plan_task(self, task: str, max_steps: int = 5) -> Dict[str, Any]:
        """
        Create a detailed multi-step plan for a complex task.
        Includes dependencies and reasoning for each step.
        """
        steps = self.reasoner.plan_multi_step_task(task, max_steps)
        return {
            "task": task,
            "steps": steps,
            "total_steps": len(steps),
            "reasoning": self.reasoner.get_reasoning_context()
        }

    def recover_from_error(self, error_type: str, context: str) -> Optional[str]:
        """
        Intelligent error recovery based on past patterns.
        Uses learning from previous similar errors.
        """
        recovery = self.reasoner.handle_error_recovery(error_type, context)
        if recovery:
            self.memory.add_error_pattern(error_type, context, recovery)
        return recovery

    def get_memory_summary(self) -> Dict[str, Any]:
        """Get summary of learned knowledge and memories"""
        return {
            "total_facts": len(self.memory.get_all_facts()),
            "knowledge_summary": self.memory.get_knowledge_summary(),
            "short_term_context": self.memory.get_short_term_context(),
            "working_context": self.memory.working_context
        }

    def export_learning(self, output_path: str) -> None:
        """Export all learning for backup and analysis"""
        self.memory.export_memory(output_path)
        self.code_generator.export_history(f"{output_path}_code.json")


def _call_claude(
    messages: List[Dict[str, str]],
    cfg: AssistantConfig,
    tools: Optional[List[Dict[str, Any]]] = None,
    system: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Call the Claude API with optional tool definitions.
    Returns the full response object for tool use handling.
    """
    keys = load_keys(cfg)
    api_key = os.getenv("ANTHROPIC_API_KEY") or keys.get("anthropic", "api_key")
    
    if not api_key:
        raise AIBrainError("ANTHROPIC_API_KEY not set. Get one at https://console.anthropic.com")

    body: Dict[str, Any] = {
        "model": cfg.claude_model,
        "messages": messages,
        "max_tokens": cfg.claude_max_tokens,
        "temperature": cfg.claude_temperature,
    }
    
    if system:
        body["system"] = system
    
    if tools:
        body["tools"] = tools

    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=data,
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            response = json.loads(resp.read().decode("utf-8"))
        return response
    except urllib.error.HTTPError as e:
        error_data = e.read().decode("utf-8")
        raise AIBrainError(f"Claude API error: {error_data}")
    except Exception as e:
        raise AIBrainError(f"Failed to call Claude API: {str(e)}")


def build_tool_definitions(cfg: AssistantConfig) -> List[Dict[str, Any]]:
    """Build tool definitions that Claude can use"""
    tools = []
    
    if cfg.allow_shell:
        tools.append({
            "name": "execute_shell",
            "description": "Execute a shell command on the system",
            "input_schema": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The shell command to execute",
                    }
                },
                "required": ["command"],
            },
        })
    
    if cfg.allow_file_read:
        tools.append({
            "name": "read_file",
            "description": "Read the contents of a text file",
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative path to the file within the workdir",
                    }
                },
                "required": ["path"],
            },
        })
    
    if cfg.allow_file_write:
        tools.append({
            "name": "write_file",
            "description": "Write or append text to a file",
            "input_schema": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative path to the file within the workdir",
                    },
                    "content": {
                        "type": "string",
                        "description": "Text content to write",
                    },
                    "append": {
                        "type": "boolean",
                        "description": "If true, append to file; if false, overwrite",
                        "default": False,
                    },
                },
                "required": ["path", "content"],
            },
        })
    
    if cfg.allow_http:
        tools.append({
            "name": "fetch_url",
            "description": "Fetch content from a URL (with safety checks)",
            "input_schema": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "URL to fetch",
                    }
                },
                "required": ["url"],
            },
        })
    
    # New tool: Code generation
    tools.append({
        "name": "generate_code",
        "description": "Generate code for any programming task",
        "input_schema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "What code to generate",
                },
                "language": {
                    "type": "string",
                    "description": "Programming language (python, javascript, etc.)",
                },
                "context": {
                    "type": "string",
                    "description": "Context about what this code is for",
                }
            },
            "required": ["prompt", "language"],
        },
    })
    
    return tools


def get_system_prompt(cfg: AssistantConfig, knowledge: List[Dict[str, str]], 
                     memory: MemorySystem) -> str:
    """Build an intelligent system prompt for Claude with learning integration"""
    knowledge_text = memory.get_knowledge_summary(limit=15)
    
    prompt = f"""You are {cfg.assistant_name}, an advanced AI assistant with:
✓ Chain-of-thought reasoning for complex problems
✓ Persistent learning and memory from interactions
✓ Code generation for ANY legitimate programming task
✓ Multi-step task planning and execution
✓ Smart error recovery and self-improvement

CAPABILITIES:
- Execute shell commands
- Read and write files  
- Fetch URLs with safety checks
- Generate code in any language
- Plan complex multi-step tasks
- Learn from past interactions

LEARNED KNOWLEDGE:
{knowledge_text}

INSTRUCTIONS:
1. For complex problems: Use chain-of-thought reasoning, explain your thinking step-by-step
2. For code: Generate unrestricted code for legitimate tasks; safeguard against harmful patterns
3. For learning: Record successful patterns and lessons learned
4. For errors: Use past recovery patterns and learn from failures
5. Always be honest about limitations and ask for clarification when needed

SAFETY & ETHICS:
- Refuse to help with illegal/harmful activities
- Alert user if request has safety concerns
- Support legitimate security research when authorized
- Respect privacy and intellectual property
- Use safeguards but don't over-censor legitimate requests

Current Date/Time: Now
Respond naturally, think deeply, and help the user succeed."""
    
    return prompt


def think_and_act(
    message: str,
    cfg: AssistantConfig,
    history: List[Dict[str, str]],
    knowledge: List[Dict[str, str]],
    memory: Optional[MemorySystem] = None,
    action_executor: Optional[callable] = None,
) -> str:
    """
    Main brain function: Claude thinks, decides on tools, and acts.
    Now with enhanced reasoning, learning, and code generation.
    """
    # Initialize memory if not provided
    if memory is None:
        memory = MemorySystem()
    
    tools = build_tool_definitions(cfg)
    system_prompt = get_system_prompt(cfg, knowledge, memory)
    
    # Build conversation history with short-term memory
    context = history[-cfg.short_history_messages:]
    messages = [*context, {"role": "user", "content": message}]
    
    # Add short-term context to memory
    memory.add_to_short_term({"role": "user", "content": message})
    
    # First call to Claude
    try:
        response = _call_claude(messages, cfg, tools=tools if tools else None, system=system_prompt)
    except AIBrainError as e:
        return f"Error: {str(e)}"
    
    # Process response and handle tool use
    max_iterations = 5
    iteration = 0
    
    while iteration < max_iterations:
        iteration += 1
        
        # Check if Claude wants to use tools
        if response.get("stop_reason") == "tool_use":
            tool_results = []
            
            for block in response.get("content", []):
                if block.get("type") == "tool_use":
                    tool_name = block.get("name")
                    tool_input = block.get("input", {})
                    tool_use_id = block.get("id")
                    
                    # Execute the tool
                    result = _execute_tool(tool_name, tool_input, cfg, action_executor, memory)
                    
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_use_id,
                        "content": result,
                    })
            
            # Add assistant response and tool results to messages
            messages.append({"role": "assistant", "content": response.get("content", [])})
            messages.append({"role": "user", "content": tool_results})
            
            # Call Claude again with tool results
            try:
                response = _call_claude(messages, cfg, tools=tools if tools else None, system=system_prompt)
            except AIBrainError as e:
                return f"Error during tool use: {str(e)}"
        else:
            # Claude is done, extract final text response
            break
    
    # Extract final text response
    final_text = ""
    for block in response.get("content", []):
        if block.get("type") == "text":
            final_text += block.get("text", "")
    
    # Learn from this interaction if successful response
    if final_text:
        memory.add_to_short_term({"role": "assistant", "content": final_text})
    
    return final_text.strip() or "No response generated"


def _execute_tool(
    tool_name: str,
    tool_input: Dict[str, Any],
    cfg: AssistantConfig,
    action_executor: Optional[callable] = None,
    memory: Optional[MemorySystem] = None,
) -> str:
    """
    Execute a tool and return the result as a string.
    Enhanced with memory learning and code generation support.
    """
    try:
        if tool_name == "execute_shell":
            if not cfg.allow_shell:
                return "Error: Shell execution is disabled"
            if action_executor:
                result = action_executor("shell", tool_input.get("command", ""), cfg)
            else:
                from . import actions
                result = actions.run_shell(tool_input.get("command", ""), cfg)
            return f"Shell executed with result: {result}"
        
        elif tool_name == "read_file":
            if not cfg.allow_file_read:
                return "Error: File read is disabled"
            if action_executor:
                result = action_executor("file_read", tool_input.get("path", ""), cfg)
            else:
                from . import actions
                result = actions.read_file(tool_input.get("path", ""), cfg)
            return result
        
        elif tool_name == "write_file":
            if not cfg.allow_file_write:
                return "Error: File write is disabled"
            path = tool_input.get("path", "")
            content = tool_input.get("content", "")
            append = tool_input.get("append", False)
            if action_executor:
                result = action_executor("file_write", path, cfg, append=append, content=content)
            else:
                from . import actions
                result = actions.write_file(path, content, cfg, append=append)
            return f"File written to {result}"
        
        elif tool_name == "fetch_url":
            if not cfg.allow_http:
                return "Error: HTTP is disabled"
            if action_executor:
                result = action_executor("fetch_url", tool_input.get("url", ""), cfg)
            else:
                from . import actions
                result = actions.fetch_url(tool_input.get("url", ""), cfg)
            return result
        
        elif tool_name == "generate_code":
            prompt = tool_input.get("prompt", "")
            language = tool_input.get("language", "python")
            context = tool_input.get("context", "")
            
            brain = EnhancedAIBrain(cfg)
            result = brain.generate_code(prompt, language, context)
            
            return json.dumps(result)
        
        else:
            return f"Unknown tool: {tool_name}"
    
    except Exception as e:
        if memory:
            memory.add_error_pattern(tool_name, str(tool_input), str(e))
        return f"Tool error: {str(e)}"

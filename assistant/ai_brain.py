"""
AI Brain Module - Integrates Claude AI as the core reasoning engine
Supports intelligent tool use and action execution
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

from .config import AssistantConfig
from .keys import load_keys


class AIBrainError(RuntimeError):
    """Raised when AI brain operations fail"""
    pass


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
    
    return tools


def get_system_prompt(cfg: AssistantConfig, knowledge: List[Dict[str, str]], memory: List[Dict[str, str]]) -> str:
    """Build an intelligent system prompt for Claude"""
    knowledge_text = "\n".join(
        f"- {item.get('content', '')}" for item in knowledge if item.get('content')
    ) or "None"
    
    memory_text = "\n".join(
        f"- {item.get('content', '')}" for item in memory if item.get('content')
    ) or "None"
    
    prompt = f"""You are {cfg.assistant_name}, an AI assistant with direct system access.

Your capabilities:
- You can execute shell commands
- You can read and write files
- You can fetch URLs with safety checks
- You have access to persistent knowledge and memory

Guidelines:
1. Be helpful, harmless, and honest
2. Ask for confirmation before executing destructive operations
3. Use tools intelligently to help the user
4. Provide clear explanations of what you're doing
5. Remember context from previous interactions

Knowledge Base:
{knowledge_text}

Long-term Memory:
{memory_text}

Current Date/Time: Use context clues if needed.
Always be concise but thorough in your responses."""
    
    return prompt


def think_and_act(
    message: str,
    cfg: AssistantConfig,
    history: List[Dict[str, str]],
    knowledge: List[Dict[str, str]],
    memory: List[Dict[str, str]],
    action_executor: Optional[callable] = None,
) -> str:
    """
    Main brain function: Claude thinks, decides on tools, and acts.
    Returns the final response to the user.
    """
    tools = build_tool_definitions(cfg)
    system_prompt = get_system_prompt(cfg, knowledge, memory)
    
    # Build conversation history
    context = history[-cfg.short_history_messages:]
    messages = [*context, {"role": "user", "content": message}]
    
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
                    result = _execute_tool(tool_name, tool_input, cfg, action_executor)
                    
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
    
    return final_text.strip() or "No response generated"


def _execute_tool(
    tool_name: str,
    tool_input: Dict[str, Any],
    cfg: AssistantConfig,
    action_executor: Optional[callable] = None,
) -> str:
    """
    Execute a tool and return the result as a string.
    If action_executor is provided, it will be used to perform actual actions.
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
        
        else:
            return f"Unknown tool: {tool_name}"
    
    except Exception as e:
        return f"Tool error: {str(e)}"

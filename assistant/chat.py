from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List

from .config import AssistantConfig
from .keys import load_keys
from . import ai_brain, ai_brain_v2, voice
from .memory_system import MemorySystem


class PermissionError(RuntimeError):
    pass


def _ensure_allowed(condition: bool, message: str) -> None:
    if not condition:
        raise PermissionError(message)


def _load_history(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _save_history(path: Path, messages: List[Dict[str, str]], limit: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    trimmed = messages[-limit:]
    with path.open("w", encoding="utf-8") as f:
        for msg in trimmed:
            f.write(json.dumps(msg, ensure_ascii=True) + "\n")


def _stub_reply(messages: List[Dict[str, str]], assistant_name: str) -> str:
    last_user = next((m["content"] for m in reversed(messages) if m.get("role") == "user"), "").lower()
    
    # Smart fallback responses with cybersecurity and cooking knowledge
    if any(w in last_user for w in ["cybersecurity", "cyber security", "cia triad"]):
        return "Cybersecurity protects systems from unauthorized access and attacks. The CIA triad (Confidentiality, Integrity, Availability) are core principles. Key defenses: firewalls, encryption, access controls, and security awareness. Llama2 will provide more detailed guidance once loaded."
    elif any(w in last_user for w in ["cyberattack", "malware", "phishing", "ddos", "ransomware", "exploit"]):
        return "Common cyberattacks include malware, phishing, DDoS, SQL injection, ransomware, and social engineering. Defense requires firewalls, IDS, VPNs, encryption, and user training. For security testing, always get written permission and use legal tools like Metasploit, Burp Suite, or Nmap."
    elif any(w in last_user for w in ["detect attack", "signs of attack", "unusual login", "outbound traffic", "unknown process", "phishing", "suspicious email"]):
        return "Attack signals: unusual login locations/times, outbound traffic spikes, unknown processes, modified startup items, sudden admin grants, disabled AV, phishing lures. Verify in logs before acting; isolate suspected hosts and escalate if confirmed."
    elif any(w in last_user for w in ["protect", "auto protect", "defense", "mfa", "patch", "backup", "firewall", "ids", "edr"]):
        return "Auto-protection playbook: patch OS/apps, enforce MFA, least privilege, firewall plus IDS/EDR, regular backups with restore tests, email filtering, strong passwords via manager, disk encryption, and network segmentation."
    elif any(w in last_user for w in ["network security", "firewall", "vpn", "encryption"]):
        return "Network security uses firewalls, VPNs, encryption, intrusion detection (IDS), and segmentation. Firewalls block unauthorized traffic. VPNs encrypt connections. Encryption protects data in transit and at rest. Full AI will explain advanced configurations."
    elif any(w in last_user for w in ["penetration test", "pen test", "ethical hack", "security test"]):
        return "Penetration testing finds vulnerabilities through authorized security testing. Tools: Metasploit, Burp Suite, Nmap, Wireshark. ALWAYS get written permission before testing. Common steps: reconnaissance, scanning, enumeration, exploitation, reporting."
    elif any(w in last_user for w in ["egg", "eggs", "scramble", "fried egg", "boil egg"]):
        return "Egg basics: scramble low-and-slow with butter for creamy texture; fry on medium heat and season after; soft-boil 6-7 min, hard-boil 10-11 min then ice bath to peel."
    elif any(w in last_user for w in ["asian", "stir fry", "wok", "soy sauce", "ginger", "garlic"]):
        return "Asian cooking: prep everything before heat, use aromatics (garlic, ginger, scallion), balance salty-sweet-acid-umami, cook hot and fast in small batches, add sauce at the end to coat."
    elif any(w in last_user for w in ["meat", "steak", "chicken", "pork", "beef", "sear"]):
        return "Meat basics: pat dry, salt early, sear for crust then finish gently; rest before slicing. Safe temps: chicken 74C/165F, ground meat 71C/160F, pork 63C/145F then rest, steak about 54-60C/130-140F for medium-rare/medium."
    elif any(w in last_user for w in ["biology", "brain", "neuron", "logic", "bias", "prefrontal"]):
        return "Human biology for reasoning: neurons signal via synapses; prefrontal cortex handles planning and logic; avoid biases (confirmation, availability). Break problems into steps, test assumptions, and stay objective."
    elif any(w in last_user for w in ["what can", "what do", "capabilities", "help"]):
        return "I can execute shell commands, read/write files, fetch URLs, remember facts you teach me, and execute multi-step tasks. Enable permissions in config to use these features. I now know about cybersecurity, defenses, cooking (eggs, Asian, meats), and some human biology for reasoning."
    elif any(w in last_user for w in ["hello", "hi", "hey", "greet"]):
        return f"Hi, I'm {assistant_name}. How can I help you?"
    elif any(w in last_user for w in ["who are", "what are you", "who is"]):
        return f"I'm {assistant_name}, your terminal assistant."
    elif any(w in last_user for w in ["thanks", "thank you"]):
        return "You're welcome! Let me know if you need anything else."
    else:
        return f"I noted your message. I can help with shell commands, file operations, web access, cybersecurity topics, cooking tips, and task automation."


def _call_openai(messages: List[Dict[str, str]], cfg: AssistantConfig) -> str:
    keys = load_keys(cfg)
    api_key = os.getenv("OPENAI_API_KEY") or keys.get("openai", "api_key")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set")

    body = {
        "model": cfg.model,
        "messages": messages,
        "temperature": 0.4,
        "max_tokens": 256,
    }
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return payload["choices"][0]["message"]["content"].strip()


def _call_local(messages: List[Dict[str, str]], cfg: AssistantConfig) -> str:
    body = json.dumps({"model": cfg.local_model, "messages": messages}).encode("utf-8")
    req = urllib.request.Request(
        cfg.local_ollama_url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    # Ollama returns either {"message": {"content": ...}} or streaming chunks; assume full reply here.
    msg = payload.get("message", {})
    content = msg.get("content") or payload.get("response")
    if not content:
        raise RuntimeError("Local model returned empty content")
    return str(content).strip()


def chat(message: str, cfg: AssistantConfig) -> str:
    _ensure_allowed(cfg.allow_chat, "Chat is disabled in config")

    history_path = Path(cfg.history_path)
    history = _load_history(history_path)

    knowledge_path = Path(cfg.knowledge_path)
    knowledge = _load_history(knowledge_path)

    memory_long_path = Path(cfg.memory_long_path)
    memory_long = _load_history(memory_long_path)

    context = history[-cfg.short_history_messages :]
    
    # Use the new enhanced AI brain (v2) with full intelligence
    if cfg.use_ai_brain:
        try:
            # Initialize memory system for persistent learning
            memory_system = MemorySystem()
            
            # Use enhanced brain with all capabilities
            reply = ai_brain_v2.think_and_act(
                message, cfg, context, knowledge, memory_system
            )
            
            # Learn from this interaction
            brain = ai_brain_v2.EnhancedAIBrain(cfg)
            brain.learn_from_interaction(message, reply, successful=True)
            
        except Exception as e:
            # Fallback to old brain if enhanced one fails
            try:
                reply = ai_brain.think_and_act(
                    message, cfg, context, knowledge, memory_long
                )
            except Exception:
                reply = _fallback_chat(message, context, knowledge, memory_long, cfg)
    else:
        # Use legacy method (OpenAI/Local/Stub)
        reply = _legacy_chat(message, context, knowledge, memory_long, cfg)

    voice.maybe_speak(
        cfg.enable_voice,
        reply,
        engine=cfg.voice_engine,
        voice=cfg.voice_name,
        rate=cfg.voice_rate,
        volume=cfg.voice_volume,
    )

    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": reply})
    _save_history(history_path, history, cfg.max_history_messages)
    return reply


def _fallback_chat(
    message: str,
    context: List[Dict[str, str]],
    knowledge: List[Dict[str, str]],
    memory_long: List[Dict[str, str]],
    cfg: AssistantConfig
) -> str:
    """Fallback to legacy chat when AI brain fails"""
    try:
        return _legacy_chat(message, context, knowledge, memory_long, cfg)
    except Exception:
        return _stub_reply(context + [{"role": "user", "content": message}], cfg.assistant_name)


def _legacy_chat(
    message: str,
    context: List[Dict[str, str]],
    knowledge: List[Dict[str, str]],
    memory_long: List[Dict[str, str]],
    cfg: AssistantConfig
) -> str:
    """Original chat method using OpenAI or local models"""
    system_prompt = {
        "role": "system",
        "content": (
            f"You are {cfg.assistant_name}, a direct terminal helper. "
            "Be concise. If asked to run risky actions, ask for confirmation."
        ),
    }
    knowledge_trimmed = knowledge[-cfg.max_knowledge_items :]
    memory_trimmed = memory_long[-cfg.max_memory_long :]
    messages = [system_prompt, *knowledge_trimmed, *memory_trimmed, *context, {"role": "user", "content": message}]

    try:
        provider = cfg.model_provider
        if provider == "local":
            reply = _call_local(messages, cfg)
        elif provider == "openai":
            reply = _call_openai(messages, cfg)
        elif provider == "auto":
            try:
                reply = _call_local(messages, cfg)
            except Exception:
                reply = _call_openai(messages, cfg)
        else:
            reply = _call_openai(messages, cfg)
    except Exception:
        reply = _stub_reply(messages, cfg.assistant_name)
    
    return reply


def add_knowledge(entry: str, cfg: AssistantConfig) -> None:
    _ensure_allowed(cfg.allow_chat, "Chat is disabled in config")
    path = Path(cfg.knowledge_path)
    messages = _load_history(path)
    messages.append({"role": "system", "content": entry})
    _save_history(path, messages, cfg.max_knowledge_items)


def list_knowledge(cfg: AssistantConfig) -> List[Dict[str, str]]:
    path = Path(cfg.knowledge_path)
    return _load_history(path)[-cfg.max_knowledge_items :]


def add_memory(entry: str, cfg: AssistantConfig) -> None:
    _ensure_allowed(cfg.allow_chat, "Chat is disabled in config")
    path = Path(cfg.memory_long_path)
    messages = _load_history(path)
    messages.append({"role": "system", "content": entry})
    _save_history(path, messages, cfg.max_memory_long)


def list_memory(cfg: AssistantConfig) -> List[Dict[str, str]]:
    path = Path(cfg.memory_long_path)
    return _load_history(path)[-cfg.max_memory_long :]

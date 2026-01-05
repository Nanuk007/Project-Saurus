from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import List, Tuple


CONFIG_DIR_NAME = ".assistant"
CONFIG_FILE_NAME = "config.json"


@dataclass
class AssistantConfig:
    allow_shell: bool = False
    allow_file_write: bool = False
    allow_file_read: bool = True
    allow_http: bool = False
    allow_chat: bool = False
    assistant_name: str = "Saurus"
    history_path: str = ".assistant/history.jsonl"
    max_history_messages: int = 30
    model: str = "gpt-4o-mini"
    model_provider: str = "openai"  # openai | local | auto (auto tries local then openai)
    local_model: str = "llama3"
    local_ollama_url: str = "http://localhost:11434/api/chat"
    knowledge_path: str = ".assistant/knowledge.jsonl"
    max_knowledge_items: int = 10
    memory_long_path: str = ".assistant/memory_long.jsonl"
    max_memory_long: int = 10000
    short_history_messages: int = 30
    enable_voice: bool = False
    voice_engine: str = "edge"  # "sapi" (Windows built-in) or "edge" (edge-tts, natural voices)
    voice_name: str = "en-US-GuyNeural"  # edge-tts: en-US-GuyNeural, en-US-AndrewNeural; sapi: Microsoft Zira Desktop
    voice_rate: int = 0  # edge-tts: -100 to +100 (percentage); sapi: -10 to 10
    voice_volume: int = 100  # 0 to 100
    enable_voice_input: bool = False  # Enable speech recognition (microphone input)
    voice_input_timeout: int = 5  # Seconds to wait for speech to start
    voice_input_phrase_limit: int = 10  # Max seconds for a single phrase
    voice_input_language: str = "en-US"  # Language code for speech recognition
    search_provider: str = "brave"
    searx_url: str = ""
    https_only: bool = True
    allow_ip_urls: bool = False
    allow_non_default_ports: bool = False
    domain_allowlist: List[str] = field(default_factory=list)
    max_body_bytes: int = 524288
    request_timeout: float = 10.0
    max_redirects: int = 1
    http_log_path: str = ".assistant/http.log"
    api_keys_path: str = ".assistant/api_keys.json"
    workdir: str = "."
    # Claude AI Brain settings
    use_ai_brain: bool = True  # Enable the AI brain (Claude)
    claude_model: str = "claude-3-5-sonnet-20241022"  # Latest Claude model
    claude_max_tokens: int = 2048
    claude_temperature: float = 0.7

    @classmethod
    def from_dict(cls, data: dict) -> "AssistantConfig":
        merged = {**asdict(cls()), **data}
        return cls(**merged)


def default_config() -> AssistantConfig:
    return AssistantConfig()


def config_path(base: Path | None = None) -> Path:
    root = base or Path.cwd()
    return root / CONFIG_DIR_NAME / CONFIG_FILE_NAME


def ensure_config(path: Path | None = None) -> Tuple[AssistantConfig, Path, bool]:
    cfg_path = path or config_path()
    created = False
    if not cfg_path.parent.exists():
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
    if cfg_path.exists():
        cfg = load_config(cfg_path)
    else:
        cfg = default_config()
        save_config(cfg, cfg_path)
        created = True
    return cfg, cfg_path, created


def load_config(path: Path | None = None) -> AssistantConfig:
    cfg_path = path or config_path()
    if not cfg_path.exists():
        raise FileNotFoundError(f"Config not found at {cfg_path}")
    with cfg_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return AssistantConfig.from_dict(data)


def save_config(cfg: AssistantConfig, path: Path | None = None) -> None:
    cfg_path = path or config_path()
    if not cfg_path.parent.exists():
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
    with cfg_path.open("w", encoding="utf-8") as f:
        json.dump(asdict(cfg), f, indent=2)

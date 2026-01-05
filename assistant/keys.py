from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

from .config import AssistantConfig


class KeyStore:
    def __init__(self, data: Dict[str, Any]):
        self.data = data

    def get(self, section: str, key: str, env_var: Optional[str] = None) -> Optional[str]:
        if env_var and env_var in os.environ:
            return os.environ[env_var]
        val = self.data.get(section, {})
        return val.get(key)


def load_keys(cfg: AssistantConfig) -> KeyStore:
    path = Path(cfg.api_keys_path)
    if not path.exists():
        return KeyStore({})
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return KeyStore(data if isinstance(data, dict) else {})
    except Exception:
        return KeyStore({})

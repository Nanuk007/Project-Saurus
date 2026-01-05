from __future__ import annotations

import json
from typing import Dict, List, Optional
from urllib import parse

from . import actions
from .config import AssistantConfig
from .keys import KeyStore, load_keys


class SearchError(RuntimeError):
    pass


def _brave_search(query: str, cfg: AssistantConfig, keys: KeyStore, limit: int = 5) -> List[Dict[str, str]]:
    api_key = keys.get("brave", "api_key", env_var="BRAVE_API_KEY")
    if not api_key:
        raise SearchError("Missing Brave API key (set BRAVE_API_KEY or brave.api_key in api_keys.json)")
    params = parse.urlencode({"q": query, "count": limit})
    url = f"https://api.search.brave.com/res/v1/web/search?{params}"
    headers = {"X-Subscription-Token": api_key}
    body = actions.fetch_url(url, cfg, max_bytes=262144)
    data = json.loads(body)
    results = []
    for item in data.get("web", {}).get("results", []):
        results.append({"title": item.get("title", ""), "url": item.get("url", ""), "snippet": item.get("description", "")})
    return results


def _google_search(query: str, cfg: AssistantConfig, keys: KeyStore, limit: int = 5) -> List[Dict[str, str]]:
    api_key = keys.get("google", "api_key", env_var="GOOGLE_API_KEY")
    cx = keys.get("google", "cx", env_var="GOOGLE_CX")
    if not api_key or not cx:
        raise SearchError("Missing Google Custom Search key or cx (set GOOGLE_API_KEY/GOOGLE_CX or google.api_key/cx in api_keys.json)")
    params = parse.urlencode({"q": query, "key": api_key, "cx": cx, "num": min(limit, 10)})
    url = f"https://www.googleapis.com/customsearch/v1?{params}"
    body = actions.fetch_url(url, cfg, max_bytes=262144)
    data = json.loads(body)
    results = []
    for item in data.get("items", []) or []:
        results.append({"title": item.get("title", ""), "url": item.get("link", ""), "snippet": item.get("snippet", "")})
    return results


def search(query: str, cfg: AssistantConfig, limit: int = 5, provider: Optional[str] = None) -> List[Dict[str, str]]:
    keys = load_keys(cfg)
    provider_eff = (provider or cfg.search_provider or "brave").lower()
    if provider_eff == "brave":
        return _brave_search(query, cfg, keys, limit=limit)
    if provider_eff == "google":
        return _google_search(query, cfg, keys, limit=limit)
    raise SearchError(f"Unsupported search provider: {provider_eff}")

from __future__ import annotations

import base64
import json
from typing import Dict
from urllib import request

from .config import AssistantConfig
from .keys import KeyStore, load_keys
from .actions import PermissionError


class TradingError(RuntimeError):
    pass


def _alpaca_headers(keys: KeyStore) -> Dict[str, str]:
    key = keys.get("trading", "api_key", env_var="ALPACA_KEY")
    secret = keys.get("trading", "api_secret", env_var="ALPACA_SECRET")
    if not key or not secret:
        raise TradingError("Missing Alpaca paper trading keys (set ALPACA_KEY/ALPACA_SECRET or trading.api_key/api_secret)")
    return {
        "APCA-API-KEY-ID": key,
        "APCA-API-SECRET-KEY": secret,
        "Content-Type": "application/json",
    }


def paper_order(symbol: str, side: str, qty: float, cfg: AssistantConfig, execute: bool = False) -> str:
    if not cfg.allow_http:
        raise PermissionError("HTTP requests are disabled in config")
    keys = load_keys(cfg)
    headers = _alpaca_headers(keys)
    side_l = side.lower()
    if side_l not in {"buy", "sell"}:
        raise TradingError("Side must be buy or sell")
    body = json.dumps({"symbol": symbol.upper(), "qty": qty, "side": side_l, "type": "market", "time_in_force": "gtc"}).encode("utf-8")
    if not execute:
        return "Dry-run: order not sent. Use --execute to send to Alpaca paper trading."
    req = request.Request(
        "https://paper-api.alpaca.markets/v2/orders",
        data=body,
        headers=headers,
        method="POST",
    )
    try:
        with request.urlopen(req, timeout=10) as resp:
            data = resp.read().decode("utf-8")
            return f"Order placed: {data}"
    except Exception as exc:
        raise TradingError(f"Order failed: {exc}")

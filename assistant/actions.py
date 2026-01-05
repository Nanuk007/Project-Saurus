from __future__ import annotations

import ipaddress
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib import error, parse, request

from .config import AssistantConfig


class PermissionError(RuntimeError):
    pass


def _ensure_allowed(condition: bool, message: str) -> None:
    if not condition:
        raise PermissionError(message)


def _resolve_within(base: Path, target: Path) -> Path:
    base_resolved = base.resolve()
    target_resolved = (base / target).resolve()
    if not str(target_resolved).startswith(str(base_resolved)):
        raise PermissionError("Path escapes allowed workdir")
    return target_resolved


def run_shell(command: str, cfg: AssistantConfig) -> int:
    _ensure_allowed(cfg.allow_shell, "Shell execution is disabled in config")
    result = subprocess.run(command, shell=True)
    return result.returncode


def write_file(path: str, text: str, cfg: AssistantConfig, append: bool = False) -> Path:
    _ensure_allowed(cfg.allow_file_write, "File write is disabled in config")
    base = Path(cfg.workdir)
    dest = _resolve_within(base, Path(path))
    dest.parent.mkdir(parents=True, exist_ok=True)
    mode = "a" if append else "w"
    with dest.open(mode, encoding="utf-8") as f:
        f.write(text)
    return dest


def read_file(path: str, cfg: AssistantConfig) -> str:
    _ensure_allowed(cfg.allow_file_read, "File read is disabled in config")
    base = Path(cfg.workdir)
    src = _resolve_within(base, Path(path))
    with src.open("r", encoding="utf-8") as f:
        return f.read()


def http_get(url: str, cfg: AssistantConfig, timeout: Optional[float] = 10.0) -> str:
    # Legacy wrapper kept for compatibility; uses hardened fetch defaults.
    return fetch_url(url, cfg, timeout=timeout)


def _log_http(cfg: AssistantConfig, entry: dict) -> None:
    try:
        path = Path(cfg.http_log_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        entry_with_ts = {"ts": datetime.now(timezone.utc).isoformat(), **entry}
        with path.open("a", encoding="utf-8") as f:
            f.write(str(entry_with_ts) + "\n")
    except Exception:
        # Logging must never break the call path.
        pass


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _is_domain_allowed(host: str, allowlist: list[str]) -> bool:
    if not allowlist:
        return True
    host = host.lower()
    for item in allowlist:
        item_l = item.lower().strip()
        if not item_l:
            continue
        if host == item_l or host.endswith("." + item_l):
            return True
    return False


def fetch_url(
    url: str,
    cfg: AssistantConfig,
    *,
    allow_insecure: bool = False,
    allow_ip: bool = False,
    allow_non_default_port: bool = False,
    force: bool = False,
    timeout: Optional[float] = None,
    max_bytes: Optional[int] = None,
) -> str:
    _ensure_allowed(cfg.allow_http, "HTTP requests are disabled in config")

    max_redirects = cfg.max_redirects
    timeout_eff = timeout if timeout is not None else cfg.request_timeout
    max_bytes_eff = max_bytes if max_bytes is not None else cfg.max_body_bytes

    def validate_target(parsed: parse.ParseResult) -> None:
        scheme = parsed.scheme.lower()
        if scheme not in {"http", "https"}:
            raise PermissionError("Only http/https schemes are allowed")
        if cfg.https_only and not allow_insecure and scheme != "https":
            raise PermissionError("HTTPS required; use --allow-insecure to override")
        host = parsed.hostname or ""
        if not host:
            raise PermissionError("URL missing host")
        if (cfg.allow_ip_urls is False) and (not allow_ip) and _is_ip(host):
            raise PermissionError("IP literals are blocked; use domain names")
        port = parsed.port
        if port is None:
            port = 443 if scheme == "https" else 80
        if scheme == "https" and port != 443 and not (cfg.allow_non_default_ports or allow_non_default_port):
            raise PermissionError("Non-default HTTPS ports blocked; use override to allow")
        if not force and not _is_domain_allowed(host, cfg.domain_allowlist):
            raise PermissionError("Domain not in allowlist; use --force to override")

    def read_response(resp) -> tuple[str, int]:
        charset = resp.headers.get_content_charset() or "utf-8"
        data = resp.read(max_bytes_eff + 1)
        if len(data) > max_bytes_eff:
            raise PermissionError("Response exceeds max allowed size")
        return data.decode(charset, errors="replace"), len(data)

    opener = request.build_opener(request.HTTPHandler, request.HTTPSHandler)
    current_url = url
    redirects = 0

    while True:
        parsed = parse.urlparse(current_url)
        validate_target(parsed)
        req = request.Request(current_url, headers={"User-Agent": "SaurusCLI/1.0"})
        try:
            with opener.open(req, timeout=timeout_eff) as resp:
                body, size = read_response(resp)
                _log_http(cfg, {"url": current_url, "status": resp.getcode(), "bytes": size, "redirects": redirects})
                return body
        except error.HTTPError as exc:
            status = exc.code
            if status in {301, 302, 303, 307, 308}:
                location = exc.headers.get("Location")
                if not location:
                    _log_http(cfg, {"url": current_url, "status": status, "bytes": 0, "redirects": redirects, "note": "redirect without location"})
                    raise PermissionError("Redirect without Location header")
                redirects += 1
                if redirects > max_redirects:
                    _log_http(cfg, {"url": current_url, "status": status, "bytes": 0, "redirects": redirects, "note": "redirect limit"})
                    raise PermissionError("Redirect limit exceeded")
                next_url = parse.urljoin(current_url, location)
                next_parsed = parse.urlparse(next_url)
                if parsed.scheme == "https" and next_parsed.scheme == "http" and (cfg.https_only and not allow_insecure):
                    _log_http(cfg, {"url": current_url, "status": status, "bytes": 0, "redirects": redirects, "note": "https downgrade"})
                    raise PermissionError("Redirect attempted to downgrade HTTPS to HTTP")
                current_url = next_url
                continue
            _log_http(cfg, {"url": current_url, "status": status, "bytes": 0, "redirects": redirects, "note": "http error"})
            raise
        except Exception as exc:
            _log_http(cfg, {"url": current_url, "status": None, "bytes": 0, "redirects": redirects, "note": f"error: {exc}"})
            raise

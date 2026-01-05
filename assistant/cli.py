from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import actions
from . import chat
from . import search
from . import trading
from . import voice
from . import voice_input
from . import reminders
from .config import AssistantConfig, ensure_config, load_config, save_config


def _print_config(cfg: AssistantConfig, cfg_path: Path, created: bool = False) -> None:
    status = "created" if created else "loaded"
    print(f"Config {status} at {cfg_path}")
    print(json.dumps(cfg.__dict__, indent=2))


def cmd_init(args: argparse.Namespace) -> int:
    cfg, path, created = ensure_config()
    if args.allow_all:
        cfg.allow_shell = True
        cfg.allow_file_write = True
        cfg.allow_http = True
        cfg.allow_chat = True
        save_config(cfg, path)
    _print_config(cfg, path, created)
    return 0


def cmd_status(_: argparse.Namespace) -> int:
    cfg, path, _ = ensure_config()
    _print_config(cfg, path)
    return 0


def cmd_shell(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        return actions.run_shell(args.command, cfg)
    except actions.PermissionError as exc:
        print(f"Permission error: {exc}", file=sys.stderr)
        return 1


def cmd_file_write(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        dest = actions.write_file(args.path, args.text, cfg, append=args.append)
        print(f"Wrote to {dest}")
        return 0
    except (actions.PermissionError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_file_read(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        content = actions.read_file(args.path, cfg)
        print(content)
        return 0
    except (actions.PermissionError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_http_get(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        body = actions.http_get(args.url, cfg, timeout=args.timeout)
        print(body)
        return 0
    except (actions.PermissionError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_chat(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        reply = chat.chat(args.message, cfg)
        print(reply)
        # Avoid double-speaking: chat() already speaks when cfg.enable_voice is True.
        if getattr(args, "speak", False) and not cfg.enable_voice:
            voice.maybe_speak(True, reply, engine=cfg.voice_engine, voice=cfg.voice_name, rate=cfg.voice_rate, volume=cfg.voice_volume)
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_chat_voice(args: argparse.Namespace) -> int:
    """Voice-to-voice conversation mode."""
    cfg = load_config()
    print("🎙️ Voice chat mode (Ctrl+C to exit)")
    print("Speak when you see the 🎤 icon...")
    
    try:
        while True:
            # Listen for user input
            user_text = voice_input.listen(
                timeout=cfg.voice_input_timeout,
                phrase_time_limit=cfg.voice_input_phrase_limit,
                language=cfg.voice_input_language
            )
            
            if not user_text:
                continue  # No speech detected, listen again
            
            print(f"You: {user_text}")
            
            # Get and speak response
            reply = chat.chat(user_text, cfg)
            print(f"{cfg.assistant_name}: {reply}")
            voice.maybe_speak(True, reply, engine=cfg.voice_engine, voice=cfg.voice_name, rate=cfg.voice_rate, volume=cfg.voice_volume)
            
    except KeyboardInterrupt:
        print("\n👋 Voice chat ended")
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_http_fetch(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        body = actions.fetch_url(
            args.url,
            cfg,
            allow_insecure=args.allow_insecure,
            allow_ip=args.allow_ip,
            allow_non_default_port=args.allow_non_default_port,
            force=args.force,
            timeout=args.timeout,
            max_bytes=args.max_bytes,
        )
        print(body)
        return 0
    except (actions.PermissionError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_search(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        results = search.search(args.query, cfg, limit=args.limit, provider=args.provider)
        for idx, item in enumerate(results, 1):
            title = item.get("title", "")
            url = item.get("url", "")
            snippet = item.get("snippet", "")
            print(f"{idx}. {title}\n   {url}\n   {snippet}\n")
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_chat_live(args: argparse.Namespace) -> int:
    cfg = load_config()
    cyan = "\x1b[36m"
    red = "\x1b[31m"
    reset = "\x1b[0m"
    print("Type 'exit' or 'quit' to leave chat.")
    try:
        while True:
            try:
                user_msg = input(f"{cyan}You{reset}: ").strip()
            except EOFError:
                break
            if user_msg.lower() in {"exit", "quit"}:
                break
            if not user_msg:
                continue
            try:
                reply = chat.chat(user_msg, cfg)
            except Exception as exc:
                print(f"Error: {exc}", file=sys.stderr)
                continue
            print(f"{red}{cfg.assistant_name}{reset}: {reply}")
            # Avoid double-speaking: chat() already speaks when cfg.enable_voice is True.
            if getattr(args, "voice", False) and not cfg.enable_voice:
                voice.maybe_speak(True, reply, engine=cfg.voice_engine, voice=cfg.voice_name, rate=cfg.voice_rate, volume=cfg.voice_volume)
    except KeyboardInterrupt:
        print("\nExiting chat.")
    return 0


def cmd_knowledge_add(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        chat.add_knowledge(args.text, cfg)
        print("Added knowledge entry.")
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_knowledge_list(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        entries = chat.list_knowledge(cfg)
        for idx, entry in enumerate(entries, 1):
            print(f"{idx}. {entry.get('content','')}")
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_memory_add(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        chat.add_memory(args.text, cfg)
        print("Added long-term memory entry.")
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_memory_list(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        entries = chat.list_memory(cfg)
        for idx, entry in enumerate(entries, 1):
            print(f"{idx}. {entry.get('content','')}")
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_reminder_add(args: argparse.Namespace) -> int:
    """Add a new reminder."""
    try:
        mgr = reminders.get_manager()
        reminder = mgr.add(args.text, args.when)
        print(f"✅ Reminder set: '{reminder.text}' {reminder.time_str}")
        from datetime import datetime
        dt = datetime.fromtimestamp(reminder.timestamp)
        print(f"   Will remind at: {dt.strftime('%Y-%m-%d %H:%M')}")
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_reminder_list(args: argparse.Namespace) -> int:
    """List active reminders."""
    try:
        mgr = reminders.get_manager()
        active = mgr.list_active()
        if not active:
            print("No active reminders")
            return 0
        
        from datetime import datetime
        print("Active reminders:")
        for r in active:
            dt = datetime.fromtimestamp(r.timestamp)
            print(f"  [{r.id}] {r.text}")
            print(f"      Due: {dt.strftime('%Y-%m-%d %H:%M')} ({r.time_str})")
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_reminder_done(args: argparse.Namespace) -> int:
    """Mark reminder as complete."""
    try:
        mgr = reminders.get_manager()
        if mgr.complete(args.id):
            print(f"✅ Marked reminder {args.id} as complete")
            return 0
        else:
            print(f"❌ Reminder {args.id} not found")
            return 1
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_always_on(args: argparse.Namespace) -> int:
    """Start always-on wake word mode."""
    try:
        from assistant import always_on
        always_on.start_always_on()
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_tray(args: argparse.Namespace) -> int:
    """Start system tray mode."""
    try:
        from assistant import system_tray
        system_tray.start_tray()
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_organize(args: argparse.Namespace) -> int:
    """Organize files in Downloads or Desktop."""
    try:
        from assistant import file_organizer
        
        if args.folder == "downloads":
            result = file_organizer.organize_downloads(dry_run=args.dry_run)
        elif args.folder == "desktop":
            result = file_organizer.organize_desktop(dry_run=args.dry_run)
        else:
            print(f"Unknown folder: {args.folder}")
            return 1
            
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def cmd_trade_paper(args: argparse.Namespace) -> int:
    cfg = load_config()
    try:
        msg = trading.paper_order(args.symbol, args.side, args.qty, cfg, execute=args.execute)
        print(msg)
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CLI assistant")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create config")
    p_init.add_argument("--allow-all", action="store_true", help="Enable all permissions")
    p_init.set_defaults(func=cmd_init)

    p_status = sub.add_parser("status", help="Show config")
    p_status.set_defaults(func=cmd_status)

    p_shell = sub.add_parser("shell", help="Run shell command")
    p_shell.add_argument("command", help="Command to run")
    p_shell.set_defaults(func=cmd_shell)

    p_fw = sub.add_parser("file-write", help="Write text to a file")
    p_fw.add_argument("path", help="Relative path within workdir")
    p_fw.add_argument("--text", required=True, help="Text to write")
    p_fw.add_argument("--append", action="store_true", help="Append instead of overwrite")
    p_fw.set_defaults(func=cmd_file_write)

    p_fr = sub.add_parser("file-read", help="Read a text file")
    p_fr.add_argument("path", help="Relative path within workdir")
    p_fr.set_defaults(func=cmd_file_read)

    p_http = sub.add_parser("http-get", help="HTTP GET a URL")
    p_http.add_argument("url", help="URL to fetch")
    p_http.add_argument("--timeout", type=float, default=10.0, help="Seconds before timeout")
    p_http.set_defaults(func=cmd_http_get)

    p_http_fetch = sub.add_parser("http-fetch", help="Secure HTTP fetch with safety checks")
    p_http_fetch.add_argument("url", help="URL to fetch")
    p_http_fetch.add_argument("--timeout", type=float, help="Override timeout seconds")
    p_http_fetch.add_argument("--max-bytes", type=int, help="Max bytes to read (overrides config)")
    p_http_fetch.add_argument("--allow-insecure", action="store_true", help="Allow http (non-https)")
    p_http_fetch.add_argument("--allow-ip", action="store_true", help="Allow IP literal hosts")
    p_http_fetch.add_argument("--allow-non-default-port", action="store_true", help="Allow ports other than 443 for https")
    p_http_fetch.add_argument("--force", action="store_true", help="Bypass domain allowlist checks")
    p_http_fetch.set_defaults(func=cmd_http_fetch)

    p_search = sub.add_parser("search", help="Web search (brave default, google supported)")
    p_search.add_argument("query", help="Search query")
    p_search.add_argument("--limit", type=int, default=5, help="Max results")
    p_search.add_argument("--provider", choices=["brave", "google"], help="Search provider")
    p_search.set_defaults(func=cmd_search)

    p_chat = sub.add_parser("chat", help="Chat with the assistant and log history")
    p_chat.add_argument("message", help="Message to send")
    p_chat.add_argument("--speak", action="store_true", help="Speak the reply using system voice")
    p_chat.set_defaults(func=cmd_chat)

    p_chat_live = sub.add_parser("chat-live", help="Interactive chat loop with colored names")
    p_chat_live.add_argument("--voice", action="store_true", help="Speak replies using system voice")
    p_chat_live.set_defaults(func=cmd_chat_live)

    p_chat_voice = sub.add_parser("chat-voice", help="Voice-to-voice conversation (hands-free)")
    p_chat_voice.set_defaults(func=cmd_chat_voice)

    p_kn_add = sub.add_parser("knowledge-add", help="Add a knowledge entry (stored as system context)")
    p_kn_add.add_argument("text", help="Knowledge text to store")
    p_kn_add.set_defaults(func=cmd_knowledge_add)

    p_kn_list = sub.add_parser("knowledge-list", help="List stored knowledge entries")
    p_kn_list.set_defaults(func=cmd_knowledge_list)

    p_mem_add = sub.add_parser("memory-add", help="Add a long-term memory entry")
    p_mem_add.add_argument("text", help="Memory text to store")
    p_mem_add.set_defaults(func=cmd_memory_add)

    p_mem_list = sub.add_parser("memory-list", help="List long-term memory entries")
    p_mem_list.set_defaults(func=cmd_memory_list)

    p_remind_add = sub.add_parser("remind", help="Add a reminder")
    p_remind_add.add_argument("text", help="Reminder text")
    p_remind_add.add_argument("when", help="When to remind (e.g., 'in 30 minutes', 'at 3pm')")
    p_remind_add.set_defaults(func=cmd_reminder_add)

    p_remind_list = sub.add_parser("reminders", help="List active reminders")
    p_remind_list.set_defaults(func=cmd_reminder_list)

    p_remind_done = sub.add_parser("reminder-done", help="Mark reminder as complete")
    p_remind_done.add_argument("id", type=int, help="Reminder ID")
    p_remind_done.set_defaults(func=cmd_reminder_done)

    p_always_on = sub.add_parser("listen", help="Always-on mode with wake word detection")
    p_always_on.set_defaults(func=cmd_always_on)

    p_tray = sub.add_parser("tray", help="Run in system tray (background mode)")
    p_tray.set_defaults(func=cmd_tray)

    p_organize = sub.add_parser("organize", help="Organize files by type")
    p_organize.add_argument("folder", choices=["downloads", "desktop"], help="Folder to organize")
    p_organize.add_argument("--dry-run", action="store_true", help="Preview only, don't move files")
    p_organize.set_defaults(func=cmd_organize)

    p_trade = sub.add_parser("trade-paper", help="Place Alpaca paper trade (dry-run by default)")
    p_trade.add_argument("symbol", help="Ticker symbol")
    p_trade.add_argument("side", choices=["buy", "sell"], help="buy or sell")
    p_trade.add_argument("qty", type=float, help="Quantity")
    p_trade.add_argument("--execute", action="store_true", help="Send order to Alpaca paper trading")
    p_trade.set_defaults(func=cmd_trade_paper)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

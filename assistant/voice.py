from __future__ import annotations

import asyncio
import os
import subprocess
import tempfile
import textwrap
from pathlib import Path


def _chunk_text(text: str, max_len: int = 700) -> list[str]:
    words = text.strip().split()
    chunks: list[str] = []
    current: list[str] = []
    length = 0
    for w in words:
        if length + len(w) + 1 > max_len and current:
            chunks.append(" ".join(current))
            current = []
            length = 0
        current.append(w)
        length += len(w) + 1
    if current:
        chunks.append(" ".join(current))
    return chunks or [text.strip()]


def _speak_edge_tts(text: str, voice: str, rate: int, volume: int) -> None:
    """Use edge-tts for natural speech."""
    try:
        import edge_tts
        from playsound import playsound
    except ImportError:
        return

    rate_str = f"{rate:+d}%" if rate != 0 else "+0%"
    volume_str = f"{volume:+d}%" if volume != 100 else "+0%"

    async def _speak_async():
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            tmp_path = Path(tmp.name)
        try:
            communicate = edge_tts.Communicate(text, voice, rate=rate_str, volume=volume_str)
            await communicate.save(str(tmp_path))
            
            # Play audio using playsound (blocks until finished)
            playsound(str(tmp_path))
        finally:
            if tmp_path.exists():
                try:
                    import time
                    time.sleep(0.2)
                    tmp_path.unlink()
                except:
                    pass

    try:
        asyncio.run(_speak_async())
    except Exception:
        pass


def _speak_sapi(text: str, voice: str, rate: int, volume: int, timeout: float = 15.0) -> None:
    """Perform best-effort text-to-speech using Windows SAPI via PowerShell with chunking to avoid truncation."""
    if not text or not text.strip():
        return

    safe_voice = voice.replace("'", "''") if voice else ""
    vol = max(0, min(100, volume))
    rate_clamped = max(-10, min(10, rate))

    creationflags = 0
    if os.name == "nt":
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)

    for snippet in _chunk_text(text, max_len=700):
        snippet = snippet.replace("@'", "@ ' ")
        ps_script = textwrap.dedent(
            f"""
            Add-Type -AssemblyName System.Speech
            $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
            $s.Volume = {vol}
            $s.Rate = {rate_clamped}
            """
        )
        if safe_voice:
            ps_script += f"$s.SelectVoice('{safe_voice}')\n"
        ps_script += "$t = @'\n" + snippet + "\n'@\n$s.Speak($t)\n"

        try:
            subprocess.run(
                [
                    "powershell",
                    "-NoLogo",
                    "-NoProfile",
                    "-Command",
                    ps_script,
                ],
                check=False,
                timeout=timeout,
                creationflags=creationflags,
            )
        except (OSError, subprocess.SubprocessError):
            return


def speak(text: str, *, engine: str = "edge", voice: str = "", rate: int = 0, volume: int = 100, timeout: float = 15.0) -> None:
    """Text-to-speech with engine selection."""
    if not text or not text.strip():
        return
    
    if engine == "edge":
        _speak_edge_tts(text, voice or "en-US-GuyNeural", rate, volume)
    else:
        _speak_sapi(text, voice, rate, volume, timeout)


def maybe_speak(enabled: bool, text: str, *, engine: str = "edge", voice: str = "", rate: int = 0, volume: int = 100) -> None:
    if not enabled:
        return
    speak(text, engine=engine, voice=voice, rate=rate, volume=volume)

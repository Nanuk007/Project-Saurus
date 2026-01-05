"""
Clipboard monitoring and history.
"""

import pyperclip
import json
import time
import threading
from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class ClipboardEntry:
    text: str
    timestamp: float
    
    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = time.time()


class ClipboardMonitor:
    def __init__(self, history_path: str = ".assistant/clipboard_history.json", max_history: int = 100):
        self.history_path = Path(history_path)
        self.max_history = max_history
        self.history: List[ClipboardEntry] = []
        self.last_value: str = ""
        self.running = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.load()
        
    def load(self):
        """Load clipboard history from disk."""
        if self.history_path.exists():
            try:
                with open(self.history_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.history = [ClipboardEntry(**entry) for entry in data]
            except Exception as e:
                print(f"Error loading clipboard history: {e}")
                
    def save(self):
        """Save clipboard history to disk."""
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            # Keep only max_history items
            if len(self.history) > self.max_history:
                self.history = self.history[-self.max_history:]
            
            with open(self.history_path, 'w', encoding='utf-8') as f:
                json.dump([asdict(e) for e in self.history], f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving clipboard history: {e}")
            
    def add_entry(self, text: str):
        """Add clipboard entry to history."""
        if not text or text == self.last_value:
            return  # Skip empty or duplicate entries
        
        # Skip very long entries (likely files)
        if len(text) > 10000:
            text = text[:10000] + "... (truncated)"
        
        entry = ClipboardEntry(text=text, timestamp=time.time())
        self.history.append(entry)
        self.last_value = text
        self.save()
        
    def get_current(self) -> str:
        """Get current clipboard content."""
        try:
            return pyperclip.paste()
        except Exception as e:
            print(f"Error reading clipboard: {e}")
            return ""
            
    def set_clipboard(self, text: str):
        """Set clipboard content."""
        try:
            pyperclip.copy(text)
            self.last_value = text
        except Exception as e:
            print(f"Error setting clipboard: {e}")
            
    def get_history(self, limit: int = 10) -> List[ClipboardEntry]:
        """Get recent clipboard history."""
        return self.history[-limit:][::-1]  # Most recent first
        
    def search_history(self, query: str, limit: int = 10) -> List[ClipboardEntry]:
        """Search clipboard history."""
        query_lower = query.lower()
        matches = [e for e in self.history if query_lower in e.text.lower()]
        return matches[-limit:][::-1]
        
    def start_monitoring(self, interval: float = 1.0):
        """Start background clipboard monitoring."""
        if self.running:
            return
            
        def monitor_loop():
            while self.running:
                try:
                    current = self.get_current()
                    if current and current != self.last_value:
                        self.add_entry(current)
                except Exception as e:
                    print(f"Clipboard monitor error: {e}")
                time.sleep(interval)
                
        self.running = True
        self.monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        self.monitor_thread.start()
        print("📋 Clipboard monitoring started")
        
    def stop_monitoring(self):
        """Stop background monitoring."""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
        print("📋 Clipboard monitoring stopped")


# Global instance
_monitor: Optional[ClipboardMonitor] = None


def get_monitor() -> ClipboardMonitor:
    """Get or create the global clipboard monitor."""
    global _monitor
    if _monitor is None:
        _monitor = ClipboardMonitor()
    return _monitor


if __name__ == "__main__":
    # Test clipboard monitoring
    monitor = ClipboardMonitor()
    
    # Show current clipboard
    current = monitor.get_current()
    print(f"Current clipboard: {current[:100]}")
    
    # Show history
    print("\nClipboard history (last 5):")
    for entry in monitor.get_history(5):
        dt = datetime.fromtimestamp(entry.timestamp)
        preview = entry.text[:50].replace('\n', ' ')
        print(f"  {dt.strftime('%H:%M:%S')} - {preview}...")
    
    # Start monitoring
    monitor.start_monitoring()
    print("\nMonitoring clipboard... Copy something to test. Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        monitor.stop_monitoring()

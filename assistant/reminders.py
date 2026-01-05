"""
Reminders and tasks system with persistent storage.
"""

import json
import schedule
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional, Dict
from dataclasses import dataclass, asdict
import threading


@dataclass
class Reminder:
    id: int
    text: str
    time_str: str  # Human readable time
    timestamp: float  # Unix timestamp
    completed: bool = False
    created_at: float = 0.0
    
    def __post_init__(self):
        if self.created_at == 0.0:
            self.created_at = time.time()


class ReminderManager:
    def __init__(self, storage_path: str = ".assistant/reminders.json"):
        self.storage_path = Path(storage_path)
        self.reminders: List[Reminder] = []
        self.next_id = 1
        self.scheduler_thread: Optional[threading.Thread] = None
        self.running = False
        self.load()
        
    def load(self):
        """Load reminders from disk."""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    self.reminders = [Reminder(**r) for r in data.get('reminders', [])]
                    self.next_id = data.get('next_id', 1)
            except Exception as e:
                print(f"Error loading reminders: {e}")
                
    def save(self):
        """Save reminders to disk."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.storage_path, 'w') as f:
                json.dump({
                    'reminders': [asdict(r) for r in self.reminders],
                    'next_id': self.next_id
                }, f, indent=2)
        except Exception as e:
            print(f"Error saving reminders: {e}")
            
    def add(self, text: str, when: str) -> Reminder:
        """
        Add a reminder with natural language time.
        
        Args:
            text: Reminder text
            when: Time string like "in 30 minutes", "at 3pm", "tomorrow at 9am"
        
        Returns:
            Created reminder
        """
        timestamp = self._parse_time(when)
        reminder = Reminder(
            id=self.next_id,
            text=text,
            time_str=when,
            timestamp=timestamp
        )
        self.reminders.append(reminder)
        self.next_id += 1
        self.save()
        return reminder
        
    def _parse_time(self, when: str) -> float:
        """Parse natural language time to Unix timestamp."""
        when = when.lower().strip()
        now = datetime.now()
        
        # "in X minutes/hours"
        if when.startswith("in "):
            parts = when[3:].split()
            if len(parts) >= 2:
                try:
                    amount = int(parts[0])
                    unit = parts[1]
                    
                    if "minute" in unit:
                        return (now + timedelta(minutes=amount)).timestamp()
                    elif "hour" in unit:
                        return (now + timedelta(hours=amount)).timestamp()
                    elif "day" in unit:
                        return (now + timedelta(days=amount)).timestamp()
                except ValueError:
                    pass
                    
        # "at HH:MM" or "at Hpm/am"
        if "at " in when:
            time_part = when.split("at ")[-1].strip()
            # Simple parsing for times like "3pm", "14:30"
            try:
                if "pm" in time_part or "am" in time_part:
                    hour = int(time_part.replace("pm", "").replace("am", "").strip())
                    if "pm" in time_part and hour < 12:
                        hour += 12
                    target = now.replace(hour=hour, minute=0, second=0, microsecond=0)
                    if target < now:
                        target += timedelta(days=1)
                    return target.timestamp()
                elif ":" in time_part:
                    h, m = map(int, time_part.split(":"))
                    target = now.replace(hour=h, minute=m, second=0, microsecond=0)
                    if target < now:
                        target += timedelta(days=1)
                    return target.timestamp()
            except ValueError:
                pass
                
        # Default: 1 hour from now
        return (now + timedelta(hours=1)).timestamp()
        
    def list_active(self) -> List[Reminder]:
        """Get all active (non-completed, future) reminders."""
        now = time.time()
        return [r for r in self.reminders if not r.completed and r.timestamp > now]
        
    def list_all(self) -> List[Reminder]:
        """Get all reminders."""
        return self.reminders.copy()
        
    def complete(self, reminder_id: int) -> bool:
        """Mark reminder as completed."""
        for r in self.reminders:
            if r.id == reminder_id:
                r.completed = True
                self.save()
                return True
        return False
        
    def delete(self, reminder_id: int) -> bool:
        """Delete a reminder."""
        before = len(self.reminders)
        self.reminders = [r for r in self.reminders if r.id != reminder_id]
        if len(self.reminders) < before:
            self.save()
            return True
        return False
        
    def check_due(self, callback=None):
        """Check for due reminders and trigger callback."""
        now = time.time()
        for reminder in self.reminders:
            if not reminder.completed and reminder.timestamp <= now:
                if callback:
                    callback(reminder)
                reminder.completed = True
        self.save()
        
    def start_background_check(self, interval_seconds: int = 60, callback=None):
        """Start background thread to check for due reminders."""
        if self.running:
            return
            
        def check_loop():
            while self.running:
                self.check_due(callback)
                time.sleep(interval_seconds)
                
        self.running = True
        self.scheduler_thread = threading.Thread(target=check_loop, daemon=True)
        self.scheduler_thread.start()
        
    def stop_background_check(self):
        """Stop background checking."""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=2)


# Global instance
_manager: Optional[ReminderManager] = None


def get_manager() -> ReminderManager:
    """Get or create the global reminder manager."""
    global _manager
    if _manager is None:
        _manager = ReminderManager()
    return _manager


if __name__ == "__main__":
    # Test reminders
    mgr = ReminderManager(".assistant/reminders.json")
    
    # Add test reminder
    r1 = mgr.add("Test reminder", "in 1 minutes")
    print(f"Added: {r1.text} at {datetime.fromtimestamp(r1.timestamp).strftime('%H:%M')}")
    
    # List active
    print("\nActive reminders:")
    for r in mgr.list_active():
        dt = datetime.fromtimestamp(r.timestamp)
        print(f"  [{r.id}] {r.text} - {dt.strftime('%Y-%m-%d %H:%M')}")

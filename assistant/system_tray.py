"""
System tray integration for always-on background mode.
"""

import pystray
from PIL import Image, ImageDraw
from pathlib import Path
import threading
import sys
from typing import Optional


class SaurusTray:
    def __init__(self):
        self.icon: Optional[pystray.Icon] = None
        self.listening = False
        
    def create_icon_image(self, color='green'):
        """Create a simple colored circle icon."""
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), 'white')
        dc = ImageDraw.Draw(image)
        
        # Draw circle
        dc.ellipse([8, 8, width-8, height-8], fill=color, outline='black')
        
        # Draw 'S' for Saurus
        dc.text((20, 18), 'S', fill='white')
        
        return image
        
    def on_clicked(self, icon, item):
        """Handle menu item clicks."""
        action = str(item)
        
        if action == "Start Voice Chat":
            self.start_voice_chat()
        elif action == "Start Listening":
            self.start_wake_word()
        elif action == "Stop Listening":
            self.stop_wake_word()
        elif action == "Organize Downloads":
            self.organize_downloads()
        elif action == "Show Reminders":
            self.show_reminders()
        elif action == "Quit":
            self.quit()
            
    def start_voice_chat(self):
        """Start voice chat in new terminal."""
        import subprocess
        subprocess.Popen([
            'powershell', '-Command',
            'cd "C:\\Users\\karaf\\OneDrive - Stredná priemyselná škola elektrotechnická\\Documents\\Projects\\Project Saurus"; python -m assistant.cli chat-voice'
        ])
        
    def start_wake_word(self):
        """Start wake word detection."""
        if not self.listening:
            self.listening = True
            self.icon.icon = self.create_icon_image('red')  # Red = listening
            # Start wake word in background thread
            from assistant import always_on
            threading.Thread(target=always_on.start_always_on, daemon=True).start()
            
    def stop_wake_word(self):
        """Stop wake word detection."""
        if self.listening:
            self.listening = False
            self.icon.icon = self.create_icon_image('green')
            
    def organize_downloads(self):
        """Run file organizer."""
        try:
            from assistant.file_organizer import organize_downloads
            result = organize_downloads(dry_run=False)
            print(f"✅ Organized {result.get('moved', 0)} files")
        except Exception as e:
            print(f"❌ Error organizing: {e}")
            
    def show_reminders(self):
        """Show active reminders in console."""
        try:
            from assistant.reminders import get_manager
            mgr = get_manager()
            active = mgr.list_active()
            if active:
                print("📋 Active Reminders:")
                for r in active:
                    print(f"  - {r.text}")
            else:
                print("No active reminders")
        except Exception as e:
            print(f"❌ Error: {e}")
            
    def quit(self):
        """Quit the application."""
        if self.icon:
            self.icon.stop()
        sys.exit(0)
        
    def run(self):
        """Start the system tray icon."""
        # Create icon with menu
        self.icon = pystray.Icon(
            "Saurus",
            self.create_icon_image('green'),
            "Saurus Assistant",
            menu=pystray.Menu(
                pystray.MenuItem("🎤 Start Voice Chat", self.on_clicked),
                pystray.MenuItem("👂 Start Listening (Wake Word)", self.on_clicked),
                pystray.MenuItem("🛑 Stop Listening", self.on_clicked),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("📁 Organize Downloads", self.on_clicked),
                pystray.MenuItem("⏰ Show Reminders", self.on_clicked),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("❌ Quit", self.on_clicked)
            )
        )
        
        print("🦖 Saurus running in system tray")
        print("Right-click the tray icon for options")
        self.icon.run()


def start_tray():
    """Start the system tray application."""
    tray = SaurusTray()
    tray.run()


if __name__ == "__main__":
    start_tray()

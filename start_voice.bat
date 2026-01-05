@echo off
cd /d "C:\Users\karaf\OneDrive - Stredná priemyselná škola elektrotechnická\Documents\Projects\Project Saurus"
echo.
echo ========================================
echo     🦖 Saurus Voice Chat Mode
echo ========================================
echo.
echo Starting voice conversation...
echo Speak when you see the 🎤 icon
echo Press Ctrl+C to exit
echo.
python -m assistant.cli chat-voice
pause

@echo off
cd /d "C:\Users\karaf\OneDrive - Stredná priemyselná škola elektrotechnická\Documents\Projects\Project Saurus"
echo.
echo ========================================
echo     🦖 Saurus Always-On Mode
echo ========================================
echo.
echo Wake word: "Hey Saurus"
echo Say it to activate, then speak your command
echo Press Ctrl+C to exit
echo.
python -m assistant.always_on
pause

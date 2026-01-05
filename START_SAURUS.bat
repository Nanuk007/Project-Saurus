@echo off
echo.
echo ========================================
echo   🦖 SAURUS LAUNCHER MENU
echo ========================================
echo.
echo Choose a mode:
echo.
echo 1. Voice Conversation (Talk to Saurus)
echo 2. Always-On Wake Word (Say "Hey Saurus")
echo 3. System Tray (Background Mode)
echo 4. Text Chat (Interactive)
echo 5. Organize Downloads
echo 6. Show Reminders
echo 7. Exit
echo.
set /p choice="Enter your choice (1-7): "

if "%choice%"=="1" goto voice
if "%choice%"=="2" goto wake
if "%choice%"=="3" goto tray
if "%choice%"=="4" goto chat
if "%choice%"=="5" goto organize
if "%choice%"=="6" goto reminders
if "%choice%"=="7" goto end

echo Invalid choice!
pause
goto end

:voice
echo.
echo Starting Voice Conversation Mode...
cd /d "C:\Users\karaf\OneDrive - Stredná priemyselná škola elektrotechnická\Documents\Projects\Project Saurus"
python -m assistant.cli chat-voice
pause
goto end

:wake
echo.
echo Starting Always-On Wake Word Mode...
echo Say "Hey Saurus" to activate!
cd /d "C:\Users\karaf\OneDrive - Stredná priemyselná škola elektrotechnická\Documents\Projects\Project Saurus"
python -m assistant.cli listen
pause
goto end

:tray
echo.
echo Starting System Tray Mode...
cd /d "C:\Users\karaf\OneDrive - Stredná priemyselná škola elektrotechnická\Documents\Projects\Project Saurus"
python -m assistant.cli tray
pause
goto end

:chat
echo.
echo Starting Interactive Text Chat...
cd /d "C:\Users\karaf\OneDrive - Stredná priemyselná škola elektrotechnická\Documents\Projects\Project Saurus"
python -m assistant.cli chat-live
pause
goto end

:organize
echo.
echo Organizing Downloads (preview)...
cd /d "C:\Users\karaf\OneDrive - Stredná priemyselná škola elektrotechnická\Documents\Projects\Project Saurus"
python -m assistant.cli organize downloads --dry-run
echo.
set /p confirm="Actually move files? (y/n): "
if /i "%confirm%"=="y" python -m assistant.cli organize downloads
pause
goto end

:reminders
echo.
echo Active Reminders:
cd /d "C:\Users\karaf\OneDrive - Stredná priemyselná škola elektrotechnická\Documents\Projects\Project Saurus"
python -m assistant.cli reminders
pause
goto end

:end

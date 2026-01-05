@echo off
echo ========================================
echo   Local AI Setup for Project Saurus
echo ========================================
echo.

echo Step 1: Installing Llama 3.2 model...
echo This will download about 2GB - be patient!
echo.

ollama pull llama3.2

echo.
echo Step 2: Testing if Ollama is running...
curl http://localhost:11434

echo.
echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo Now test your Saurus:
echo   python -m assistant.cli chat "Hello, test if you work"
echo.
echo Or start voice mode:
echo   start_voice.bat
echo.
pause

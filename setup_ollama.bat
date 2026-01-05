@echo off
echo.
echo ========================================
echo   🧠 Ollama Setup for Saurus
echo ========================================
echo.
echo Adding Ollama to PATH...
set PATH=%PATH%;C:\Users\%USERNAME%\AppData\Local\Programs\Ollama

echo Checking Ollama version...
ollama --version

echo.
echo Downloading Llama2 model (this may take a few minutes)...
echo Model size: ~4GB
echo.

ollama pull llama2

echo.
echo ========================================
echo   ✅ Setup Complete!
echo ========================================
echo.
echo Test it with:
echo   ollama run llama2
echo.
echo Or use with Saurus:
echo   python -m assistant.cli chat "Tell me about cybersecurity"
echo.
pause

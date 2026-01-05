@echo off
echo ========================================
echo   Advanced AI Models Installation
echo ========================================
echo.
echo This will install multiple AI models.
echo Choose which ones you want:
echo.
echo [1] Llama 3.2 (2GB) - ALREADY INSTALLED - Fast, good balance
echo [2] Llama 3.1 8B (4.7GB) - Smarter, better reasoning
echo [3] Llama 3.1 70B (40GB) - VERY SMART but needs 64GB RAM!
echo [4] CodeLlama 13B (7.3GB) - Best for programming
echo [5] Mistral 7B (4.1GB) - Fast and capable
echo [6] Mixtral 8x7B (26GB) - Very powerful, needs 32GB RAM
echo [7] DeepSeek Coder 33B (19GB) - Excellent for code
echo [8] Qwen 2.5 Coder 32B (19GB) - Latest coding model
echo [9] ALL Small Models (2-8GB each)
echo [0] ALL Big Models (REQUIRES 64GB+ RAM!)
echo.

set /p choice="Enter your choice (1-9): "

if "%choice%"=="2" goto llama8b
if "%choice%"=="3" goto llama70b
if "%choice%"=="4" goto codellama
if "%choice%"=="5" goto mistral
if "%choice%"=="6" goto mixtral
if "%choice%"=="7" goto deepseek
if "%choice%"=="8" goto qwen
if "%choice%"=="9" goto all_small
if "%choice%"=="0" goto all_big

echo Invalid choice!
pause
exit

:llama8b
echo Installing Llama 3.1 8B (Smarter)...
ollama pull llama3.1:8b
goto done

:llama70b
echo WARNING: This requires 64GB RAM!
echo Press Ctrl+C to cancel or
pause
ollama pull llama3.1:70b
goto done

:codellama
echo Installing CodeLlama 13B (Best for coding)...
ollama pull codellama:13b
goto done

:mistral
echo Installing Mistral 7B...
ollama pull mistral
goto done

:mixtral
echo WARNING: This requires 32GB RAM!
echo Press Ctrl+C to cancel or
pause
ollama pull mixtral
goto done

:deepseek
echo Installing DeepSeek Coder 33B (Excellent for code)...
ollama pull deepseek-coder:33b
goto done

:qwen
echo Installing Qwen 2.5 Coder 32B (Latest coding model)...
ollama pull qwen2.5-coder:32b
goto done

:all_small
echo Installing all small models (will take time)...
ollama pull llama3.1:8b
ollama pull codellama:13b
ollama pull mistral
echo Done!
goto done

:all_big
echo WARNING: Installing ALL big models requires 128GB+ RAM!
echo Press Ctrl+C to cancel or
pause
ollama pull llama3.1:70b
ollama pull mixtral
ollama pull deepseek-coder:33b
ollama pull qwen2.5-coder:32b
goto done

:done
echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo To use a model, edit .assistant/config.json:
echo   "local_model": "llama3.1:8b"
echo.
echo See MODELS_GUIDE.md for full list and comparisons
echo.
pause

@echo off
echo ========================================
echo   AI Data Storytelling Platform
echo   Powered by LangChain + Grok (xAI)
echo ========================================
echo.
echo Starting Streamlit app...
echo.
echo Open: http://localhost:8501
echo Press Ctrl+C to stop.
echo.
echo Make sure XAI_API_KEY is set in your .env file.
echo ========================================
echo.

cd /d "%~dp0"
py -m streamlit run main.py

pause

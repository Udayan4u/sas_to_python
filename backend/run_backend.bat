@echo off
echo Starting SAS to Python Backend...
call D:\AI_Project\.ai_project\Scripts\activate

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --reload-exclude "../outputs" --reload-exclude "outputs"

echo.
echo Backend running on http://localhost:8000
pause
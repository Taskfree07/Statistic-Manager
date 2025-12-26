@echo off
echo ========================================
echo  Master Analytics Hub - Startup Script
echo ========================================
echo.

echo [1/3] Starting Database Services...
docker-compose up -d
if errorlevel 1 (
    echo ERROR: Failed to start Docker services
    echo Please ensure Docker Desktop is running
    pause
    exit /b 1
)
echo Database services started successfully!
echo.

echo [2/3] Starting Backend API...
start "Analytics Backend" cmd /k "cd backend && venv\Scripts\activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo Backend starting in new window...
echo.

echo [3/3] Starting Frontend Dashboard...
timeout /t 5 /nobreak >nul
start "Analytics Frontend" cmd /k "cd frontend && npm run dev"
echo Frontend starting in new window...
echo.

echo ========================================
echo  Application Starting!
echo ========================================
echo.
echo Access URLs:
echo   Frontend Dashboard: http://localhost:3000
echo   Backend API:        http://localhost:8000
echo   API Documentation:  http://localhost:8000/docs
echo   Health Check:       http://localhost:8000/health
echo.
echo Press any key to exit this window...
pause >nul

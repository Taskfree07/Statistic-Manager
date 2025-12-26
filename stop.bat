@echo off
echo ========================================
echo  Master Analytics Hub - Shutdown Script
echo ========================================
echo.

echo Stopping Docker services...
docker-compose down
echo.

echo ========================================
echo  Services Stopped
echo ========================================
echo.
echo Note: Please close the Backend and Frontend terminal windows manually
echo.
pause

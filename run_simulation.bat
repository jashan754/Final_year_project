@echo off
echo Starting Traffic Simulation...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

REM Check if pygame is installed
python -c "import pygame" >nul 2>&1
if errorlevel 1 (
    echo Installing pygame...
    pip install pygame
    if errorlevel 1 (
        echo Error installing pygame
        pause
        exit /b 1
    )
)

REM Run the simulation
echo Running traffic simulation...
python run_simulation.py

pause


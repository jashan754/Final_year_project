# 🔧 Installation Fix

## Issue
Pygame installation fails on Windows with Python 3.12+ due to missing `distutils` module.

## Solution
**Pygame is NOT needed for the backend API!** The simulation engine is headless and doesn't require pygame.

## Updated Installation

Simply install the requirements (pygame removed):

```bash
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- flask-cors (CORS support)

## Why Pygame Was Removed

The backend simulation engine (`backend/simulation_engine.py`) is **headless** - it runs without any graphics rendering. It only:
- Tracks vehicle positions logically
- Calculates metrics
- Manages signal timing

No visual rendering is needed, so pygame is unnecessary.

## If You Need Pygame for Original Simulations

If you want to run the original `simulation.py` or `simulation Dy.py` files (which use pygame for visualization), you can:

### Option 1: Install pygame separately (if needed)
```bash
pip install pygame
```
Note: This may still fail on Python 3.12+. Use Python 3.11 or earlier if you need pygame.

### Option 2: Use the web dashboard instead
The web dashboard provides all visualization and doesn't require pygame!

## Verification

After installing, verify it works:

```bash
cd backend
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:8000
```

Then open `http://localhost:8000` in your browser.


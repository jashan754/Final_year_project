# 🚀 Quick Start Guide

## Step-by-Step Setup

### 1. Install Dependencies (One-time setup)

```bash
pip install -r requirements.txt
```

### 2. Start the Backend Server

**Windows:**
```bash
start_server.bat
```

**Linux/Mac:**
```bash
chmod +x start_server.sh
./start_server.sh
```

**Or manually:**
```bash
cd backend
python app.py
```

### 3. Open the Dashboard

Open your web browser and navigate to:
```
http://localhost:8000
```

### 4. Run Simulations

1. Set your desired simulation time (default: 300 seconds)
2. Click **"Start Static Simulation"** - Wait for it to complete
3. Click **"Start Dynamic Simulation"** - Wait for it to complete
4. Click **"Compare Results"** to see the comparison

## 📊 What You'll See

### During Simulation:
- Real-time progress bars
- Live metrics updates
- Vehicle count charts
- Queue length tracking

### After Comparison:
- Side-by-side metric comparison
- Percentage improvements
- Visual bar charts
- Performance analysis

## 🎯 Expected Results

The **Dynamic System** typically shows:
- ✅ 10-30% more vehicles passed
- ✅ 15-40% reduction in waiting time
- ✅ 20-50% reduction in queue length
- ✅ Better green time utilization

## ⚠️ Troubleshooting

**Port already in use?**
- Change port in `backend/app.py`: `app.run(port=8001)`

**Module not found?**
- Run: `pip install -r requirements.txt`

**Simulation not starting?**
- Check backend console for errors
- Ensure Python 3.8+ is installed

## 📖 Full Documentation

See `README_FRONTEND.md` for detailed documentation.


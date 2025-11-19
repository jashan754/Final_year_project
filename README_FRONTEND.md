# Traffic Management System - Frontend Integration

This document describes the frontend integration for comparing Static vs Dynamic traffic signal control systems.

## 🏗️ Architecture Overview

### Backend (Flask API)
- **Location**: `backend/`
- **Files**:
  - `app.py`: Flask REST API server
  - `simulation_engine.py`: Headless simulation engine (no pygame rendering)

### Frontend (Web Dashboard)
- **Location**: `frontend/`
- **Files**:
  - `index.html`: Main dashboard HTML
  - `styles.css`: Styling and responsive design
  - `app.js`: JavaScript for API communication and chart updates

## 📊 Key Performance Indicators (KPIs)

The dashboard tracks and compares the following metrics:

### 1. **Total Vehicles Passed**
   - Count of vehicles that successfully crossed the intersection
   - Shows throughput capacity of each system

### 2. **Average Waiting Time**
   - Average time vehicles wait at the intersection
   - Measured from vehicle creation to crossing
   - Lower is better

### 3. **Throughput (vehicles/second)**
   - Rate at which vehicles pass through the intersection
   - Calculated as: Total Vehicles / Simulation Time
   - Higher is better

### 4. **Maximum Queue Length**
   - Peak number of vehicles waiting at any point
   - Indicates congestion levels
   - Lower is better

### 5. **Green Time Utilization**
   - Percentage of time signals are green
   - Shows efficiency of signal timing
   - Higher indicates better utilization

### 6. **Average Green Time**
   - Average duration of green signals
   - Dynamic system adjusts this based on traffic

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Edge)

### Step 1: Install Dependencies

```bash
cd Traffic-Management-Using-AI
pip install -r requirements.txt
```

### Step 2: Start Backend Server

```bash
cd backend
python app.py
```

The server will start on `http://localhost:8000`

### Step 3: Open Frontend

Open `frontend/index.html` in your web browser, or serve it through the Flask app (it's already configured to serve static files).

Navigate to: `http://localhost:8000`

## 📖 Usage Guide

### Running Simulations

1. **Set Simulation Time**: Adjust the simulation duration (default: 300 seconds)

2. **Start Static Simulation**: 
   - Click "Start Static Simulation"
   - Uses fixed green time (20 seconds, max 60 seconds)
   - Slower vehicle speeds

3. **Start Dynamic Simulation**:
   - Click "Start Dynamic Simulation"
   - Uses adaptive green time (10-40 seconds based on traffic)
   - Faster vehicle speeds

4. **Compare Results**:
   - After both simulations complete, click "Compare Results"
   - View side-by-side comparison of all KPIs
   - See percentage improvements/reductions

### Understanding the Dashboard

#### Real-time Metrics
- **Simulation Status Cards**: Show progress and current status
- **Metrics Grid**: Displays current values for both simulations
- **Progress Bars**: Visual indication of simulation progress

#### Comparison Section
- **Bar Charts**: Visual comparison of key metrics
- **Improvement Percentages**: Shows how much better/worse dynamic performs
- **Color Coding**: 
  - Green = Improvement
  - Red = Degradation

#### Charts
- **Vehicle Count Chart**: Real-time tracking of vehicles crossing
- **Queue Length Chart**: Shows congestion over time
- **Green Time Chart**: Average green time per signal

## 🔍 Key Differences: Static vs Dynamic

### Static System
- **Green Time**: Fixed at 20 seconds (max 60s)
- **Vehicle Speeds**: Slower (car: 2.25, bus: 1.8, etc.)
- **Adaptation**: None - timing never changes
- **Use Case**: Traditional traffic lights

### Dynamic System
- **Green Time**: Adaptive (10-40 seconds based on traffic)
- **Vehicle Speeds**: Faster (car: 4, bus: 3, etc.)
- **Adaptation**: Adjusts every cycle based on vehicle count
- **Use Case**: AI-powered smart traffic management

## 📈 Expected Results

Based on the simulation logic, you should typically see:

1. **Dynamic System Advantages**:
   - Higher throughput (more vehicles pass)
   - Lower average waiting time
   - Better queue management
   - More efficient green time utilization

2. **Improvement Metrics**:
   - 10-30% more vehicles passed
   - 15-40% reduction in waiting time
   - 20-50% reduction in max queue length
   - 5-15% improvement in throughput

## 🛠️ Customization

### Adjusting Simulation Parameters

Edit `backend/simulation_engine.py`:

```python
# Vehicle speeds
self.speeds = {'car': 4, 'bus': 3, ...}

# Signal timing
self.default_green = 20
self.default_maximum = 40  # For dynamic

# Vehicle generation rate
time.sleep(0.5)  # In _generate_vehicles_loop
```

### Modifying KPIs

Add new metrics in:
1. `backend/simulation_engine.py` - Track the metric
2. `backend/app.py` - Include in API response
3. `frontend/app.js` - Display the metric
4. `frontend/index.html` - Add UI element

## 🐛 Troubleshooting

### Backend won't start
- Check if port 5000 is already in use
- Verify all dependencies are installed
- Check Python version (3.8+)

### Frontend not loading
- Ensure backend is running
- Check browser console for errors
- Verify CORS is enabled (flask-cors installed)

### Simulations not completing
- Check backend console for errors
- Verify simulation time is reasonable (60-600 seconds)
- Check system resources (CPU/memory)

## 📝 API Endpoints

- `POST /api/start-simulation`: Start a new simulation
- `GET /api/simulation-status/<sim_id>`: Get current status
- `GET /api/simulation-results/<sim_id>`: Get final results
- `POST /api/compare-simulations`: Compare two simulations
- `GET /api/list-simulations`: List all simulations

## 🎯 Future Enhancements

Potential additions:
- Real-time video feed from simulation
- Export results to CSV/PDF
- Historical data storage
- Multiple intersection support
- Machine learning predictions
- Weather/traffic condition variables

## 📄 License

This project is part of a traffic management research system.


from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import threading
import time
import json
from simulation_engine import SimulationEngine

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Store running simulations
running_simulations = {}
simulation_results = {}

@app.route('/')
def index():
    return send_from_directory('../frontend', 'home.html')

@app.route('/home.html')
def home():
    return send_from_directory('../frontend', 'home.html')

@app.route('/dashboard.html')
def dashboard():
    return send_from_directory('../frontend', 'dashboard.html')

@app.route('/styles.css')
def serve_css():
    return send_from_directory('../frontend', 'styles.css')

@app.route('/landing.css')
def serve_landing_css():
    return send_from_directory('../frontend', 'landing.css')

@app.route('/dashboard.css')
def serve_dashboard_css():
    return send_from_directory('../frontend', 'dashboard.css')

@app.route('/app.js')
def serve_js():
    return send_from_directory('../frontend', 'app.js')

@app.route('/landing.js')
def serve_landing_js():
    return send_from_directory('../frontend', 'landing.js')

# Serve images
@app.route('/images/<path:filename>')
def serve_image(filename):
    return send_from_directory('../images', filename)

# Serve videos
@app.route('/Video/<path:filename>')
def serve_video(filename):
    return send_from_directory('../Video', filename)

@app.route('/vidd.mp4')
def serve_vidd():
    return send_from_directory('..', 'vidd.mp4')

@app.route('/vid3.mp4')
def serve_vid3():
    return send_from_directory('..', 'vid3.mp4')

@app.route('/api/start-simulation', methods=['POST'])
def start_simulation():
    data = request.json
    sim_type = data.get('type', 'static')  # 'static' or 'dynamic'
    sim_time = data.get('simTime', 300)
    
    sim_id = f"{sim_type}_{int(time.time())}"
    
    # Create and start simulation
    engine = SimulationEngine(sim_type, sim_time)
    thread = threading.Thread(target=engine.run, daemon=True)
    thread.start()
    
    running_simulations[sim_id] = engine
    
    return jsonify({
        'simId': sim_id,
        'type': sim_type,
        'status': 'running'
    })

@app.route('/api/simulation-status/<sim_id>')
def get_simulation_status(sim_id):
    if sim_id not in running_simulations:
        return jsonify({'error': 'Simulation not found'}), 404
    
    engine = running_simulations[sim_id]
    metrics = engine.get_current_metrics()
    
    return jsonify({
        'simId': sim_id,
        'status': 'running' if engine.is_running() else 'completed',
        'metrics': metrics
    })

@app.route('/api/simulation-results/<sim_id>')
def get_simulation_results(sim_id):
    if sim_id not in running_simulations:
        if sim_id in simulation_results:
            return jsonify(simulation_results[sim_id])
        return jsonify({'error': 'Simulation not found'}), 404
    
    engine = running_simulations[sim_id]
    
    if not engine.is_running():
        results = engine.get_final_results()
        simulation_results[sim_id] = results
        return jsonify(results)
    
    return jsonify({
        'error': 'Simulation still running',
        'metrics': engine.get_current_metrics()
    })

@app.route('/api/compare-simulations', methods=['POST'])
def compare_simulations():
    data = request.json
    static_id = data.get('staticSimId')
    dynamic_id = data.get('dynamicSimId')
    
    if static_id not in simulation_results or dynamic_id not in simulation_results:
        return jsonify({'error': 'One or both simulations not found'}), 404
    
    static_results = simulation_results[static_id]
    dynamic_results = simulation_results[dynamic_id]
    
    comparison = {
        'totalVehicles': {
            'static': static_results['finalMetrics']['totalVehicles'],
            'dynamic': dynamic_results['finalMetrics']['totalVehicles'],
            'improvement': ((dynamic_results['finalMetrics']['totalVehicles'] - 
                           static_results['finalMetrics']['totalVehicles']) / 
                          static_results['finalMetrics']['totalVehicles'] * 100) if static_results['finalMetrics']['totalVehicles'] > 0 else 0
        },
        'averageWaitingTime': {
            'static': static_results['finalMetrics']['averageWaitingTime'],
            'dynamic': dynamic_results['finalMetrics']['averageWaitingTime'],
            'reduction': ((static_results['finalMetrics']['averageWaitingTime'] - 
                          dynamic_results['finalMetrics']['averageWaitingTime']) / 
                         static_results['finalMetrics']['averageWaitingTime'] * 100) if static_results['finalMetrics']['averageWaitingTime'] > 0 else 0
        },
        'throughput': {
            'static': static_results['finalMetrics']['throughput'],
            'dynamic': dynamic_results['finalMetrics']['throughput'],
            'improvement': ((dynamic_results['finalMetrics']['throughput'] - 
                           static_results['finalMetrics']['throughput']) / 
                          static_results['finalMetrics']['throughput'] * 100) if static_results['finalMetrics']['throughput'] > 0 else 0
        },
        'maxQueueLength': {
            'static': static_results['finalMetrics']['maxQueueLength'],
            'dynamic': dynamic_results['finalMetrics']['maxQueueLength'],
            'reduction': ((static_results['finalMetrics']['maxQueueLength'] - 
                         dynamic_results['finalMetrics']['maxQueueLength']) / 
                        static_results['finalMetrics']['maxQueueLength'] * 100) if static_results['finalMetrics']['maxQueueLength'] > 0 else 0
        },
        'greenTimeUtilization': {
            'static': static_results['finalMetrics']['greenTimeUtilization'],
            'dynamic': dynamic_results['finalMetrics']['greenTimeUtilization'],
            'improvement': ((dynamic_results['finalMetrics']['greenTimeUtilization'] - 
                           static_results['finalMetrics']['greenTimeUtilization']) / 
                          static_results['finalMetrics']['greenTimeUtilization'] * 100) if static_results['finalMetrics']['greenTimeUtilization'] > 0 else 0
        }
    }
    
    return jsonify(comparison)

@app.route('/api/list-simulations')
def list_simulations():
    return jsonify({
        'running': list(running_simulations.keys()),
        'completed': list(simulation_results.keys())
    })

if __name__ == '__main__':
    app.run(debug=True, port=8000, threaded=True)

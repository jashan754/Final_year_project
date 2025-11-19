import random
import math
import time
import threading
import copy
from collections import defaultdict

class SimulationEngine:
    def __init__(self, sim_type='static', sim_time=300):
        self.sim_type = sim_type
        self.sim_time = sim_time
        self.running = False
        self.time_elapsed = 0
        
        # Metrics tracking
        self.metrics_history = []
        self.vehicle_wait_times = []  # Track waiting time for each vehicle
        self.queue_lengths = []  # Track queue length over time
        self.green_times = []  # Track green time durations
        
        # Initialize based on simulation type
        if sim_type == 'dynamic':
            self.default_maximum = 40
            self.speeds = {'car': 4, 'bus': 3, 'truck': 3, 'rickshaw': 4, 'bike': 4.5}
        else:  # static
            self.default_maximum = 60
            self.speeds = {'car': 2.25, 'bus': 1.8, 'truck': 1.8, 'rickshaw': 2, 'bike': 2.5}
        
        self.default_red = 150
        self.default_yellow = 5
        self.default_green = 20
        self.default_minimum = 10
        
        self.no_of_signals = 4
        self.current_green = 0
        self.next_green = 1
        self.current_yellow = 0
        
        self.car_time = 2
        self.bike_time = 1
        self.rickshaw_time = 2.25
        self.bus_time = 2.5
        self.truck_time = 2.5
        self.no_of_lanes = 2
        self.detection_time = 5
        
        self.signals = []
        self.vehicles = {
            'right': {0: [], 1: [], 2: [], 'crossed': 0},
            'down': {0: [], 1: [], 2: [], 'crossed': 0},
            'left': {0: [], 1: [], 2: [], 'crossed': 0},
            'up': {0: [], 1: [], 2: [], 'crossed': 0}
        }
        self.vehicle_types = {0: 'car', 1: 'bus', 2: 'truck', 3: 'rickshaw', 4: 'bike'}
        self.direction_numbers = {0: 'right', 1: 'down', 2: 'left', 3: 'up'}
        
        # Vehicle creation tracking
        self.vehicle_creation_times = {}  # Track when each vehicle was created
        self.vehicle_cross_times = {}  # Track when each vehicle crossed
        
    def initialize_signals(self):
        ts1 = TrafficSignal(0, self.default_yellow, self.default_green, 
                           self.default_minimum, self.default_maximum)
        self.signals.append(ts1)
        ts2 = TrafficSignal(ts1.red + ts1.yellow + ts1.green, self.default_yellow, 
                           self.default_green, self.default_minimum, self.default_maximum)
        self.signals.append(ts2)
        ts3 = TrafficSignal(self.default_red, self.default_yellow, self.default_green,
                           self.default_minimum, self.default_maximum)
        self.signals.append(ts3)
        ts4 = TrafficSignal(self.default_red, self.default_yellow, self.default_green,
                           self.default_minimum, self.default_maximum)
        self.signals.append(ts4)
    
    def set_time(self):
        """Calculate dynamic green time based on vehicle count"""
        if self.sim_type == 'static':
            return  # Static simulation uses fixed times
        
        no_of_cars = no_of_buses = no_of_trucks = no_of_rickshaws = no_of_bikes = 0
        
        direction = self.direction_numbers[self.next_green]
        
        # Count vehicles in lane 0 (bikes)
        for vehicle in self.vehicles[direction][0]:
            if not vehicle.crossed:
                no_of_bikes += 1
        
        # Count vehicles in lanes 1 and 2
        for i in range(1, 3):
            for vehicle in self.vehicles[direction][i]:
                if not vehicle.crossed:
                    vclass = vehicle.vehicle_class
                    if vclass == 'car':
                        no_of_cars += 1
                    elif vclass == 'bus':
                        no_of_buses += 1
                    elif vclass == 'truck':
                        no_of_trucks += 1
                    elif vclass == 'rickshaw':
                        no_of_rickshaws += 1
        
        green_time = math.ceil(
            ((no_of_cars * self.car_time) + 
             (no_of_rickshaws * self.rickshaw_time) + 
             (no_of_buses * self.bus_time) + 
             (no_of_trucks * self.truck_time) + 
             (no_of_bikes * self.bike_time)) / (self.no_of_lanes + 1)
        )
        
        if green_time < self.default_minimum:
            green_time = self.default_minimum
        elif green_time > self.default_maximum:
            green_time = self.default_maximum
        
        self.signals[self.next_green].green = green_time
        self.green_times.append(green_time)
    
    def update_values(self):
        for i in range(self.no_of_signals):
            if i == self.current_green:
                if self.current_yellow == 0:
                    self.signals[i].green -= 1
                    self.signals[i].total_green_time += 1
                else:
                    self.signals[i].yellow -= 1
            else:
                self.signals[i].red -= 1
    
    def calculate_queue_length(self):
        """Calculate total queue length across all directions"""
        total_queue = 0
        for direction in ['right', 'down', 'left', 'up']:
            for lane in [0, 1, 2]:
                for vehicle in self.vehicles[direction][lane]:
                    if not vehicle.crossed:
                        total_queue += 1
        return total_queue
    
    def track_metrics(self):
        """Record current metrics snapshot"""
        queue_length = self.calculate_queue_length()
        self.queue_lengths.append(queue_length)
        
        total_vehicles_crossed = sum(
            self.vehicles[direction]['crossed'] 
            for direction in ['right', 'down', 'left', 'up']
        )
        
        # Calculate average waiting time for vehicles that have crossed
        avg_wait_time = 0
        if self.vehicle_wait_times:
            avg_wait_time = sum(self.vehicle_wait_times) / len(self.vehicle_wait_times)
        
        metrics = {
            'time': self.time_elapsed,
            'totalVehiclesCrossed': total_vehicles_crossed,
            'queueLength': queue_length,
            'averageWaitingTime': avg_wait_time,
            'currentGreen': self.current_green,
            'greenTime': self.signals[self.current_green].green if self.current_green < len(self.signals) else 0
        }
        
        self.metrics_history.append(metrics)
    
    def generate_vehicle(self):
        """Generate a new vehicle"""
        vehicle_type = random.randint(0, 4)
        if vehicle_type == 4:
            lane_number = 0
        else:
            lane_number = random.randint(0, 1) + 1
        
        will_turn = 0
        if lane_number == 2:
            temp = random.randint(0, 4)
            if temp <= 2:
                will_turn = 1
        
        temp = random.randint(0, 999)
        direction_number = 0
        a = [400, 800, 900, 1000]
        if temp < a[0]:
            direction_number = 0
        elif temp < a[1]:
            direction_number = 1
        elif temp < a[2]:
            direction_number = 2
        elif temp < a[3]:
            direction_number = 3
        
        direction = self.direction_numbers[direction_number]
        vehicle = Vehicle(lane_number, self.vehicle_types[vehicle_type], 
                         direction_number, direction, will_turn, self)
        
        # Track creation time
        vehicle_id = id(vehicle)
        self.vehicle_creation_times[vehicle_id] = self.time_elapsed
        
        return vehicle
    
    def run(self):
        """Main simulation loop"""
        self.running = True
        self.initialize_signals()
        
        # Start vehicle generation thread
        vehicle_thread = threading.Thread(target=self._generate_vehicles_loop, daemon=True)
        vehicle_thread.start()
        
        # Main simulation loop
        start_time = time.time()
        last_update = time.time()
        
        while self.time_elapsed < self.sim_time and self.running:
            current_time = time.time()
            elapsed = current_time - last_update
            
            if elapsed >= 1.0:  # Update every second
                self.time_elapsed += 1
                last_update = current_time
                
                # Update signal timers
                self.update_values()
                
                # Move vehicles
                for direction in ['right', 'down', 'left', 'up']:
                    for lane in [0, 1, 2]:
                        for vehicle in list(self.vehicles[direction][lane]):
                            vehicle.move()
                            # Track when vehicle crosses
                            if vehicle.crossed and id(vehicle) in self.vehicle_creation_times:
                                vehicle_id = id(vehicle)
                                if vehicle_id not in self.vehicle_cross_times:
                                    wait_time = self.time_elapsed - self.vehicle_creation_times[vehicle_id]
                                    self.vehicle_wait_times.append(wait_time)
                                    self.vehicle_cross_times[vehicle_id] = self.time_elapsed
                
                # Check for signal changes
                if self.signals[self.current_green].green <= 0:
                    self.current_yellow = 1
                
                if self.current_yellow == 1 and self.signals[self.current_green].yellow <= 0:
                    self.current_yellow = 0
                    self.current_green = self.next_green
                    self.next_green = (self.current_green + 1) % self.no_of_signals
                    self.signals[self.next_green].red = (
                        self.signals[self.current_green].yellow + 
                        self.signals[self.current_green].green
                    )
                    # Reset signal times
                    self.signals[self.current_green].green = self.default_green
                    self.signals[self.current_green].yellow = self.default_yellow
                    self.signals[self.current_green].red = self.default_red
                
                # Dynamic time setting
                if (self.sim_type == 'dynamic' and 
                    self.signals[self.next_green].red == self.detection_time):
                    self.set_time()
                
                # Track metrics
                self.track_metrics()
                
                time.sleep(0.1)  # Small sleep to prevent CPU spinning
        
        self.running = False
    
    def _generate_vehicles_loop(self):
        """Continuously generate vehicles"""
        while self.running and self.time_elapsed < self.sim_time:
            self.generate_vehicle()
            time.sleep(0.5 if self.sim_type == 'dynamic' else 0.25)
    
    def is_running(self):
        return self.running
    
    def get_current_metrics(self):
        """Get current metrics snapshot"""
        queue_length = self.calculate_queue_length()
        total_vehicles_crossed = sum(
            self.vehicles[direction]['crossed'] 
            for direction in ['right', 'down', 'left', 'up']
        )
        
        avg_wait_time = 0
        if self.vehicle_wait_times:
            avg_wait_time = sum(self.vehicle_wait_times) / len(self.vehicle_wait_times)
        
        return {
            'timeElapsed': self.time_elapsed,
            'totalVehiclesCrossed': total_vehicles_crossed,
            'queueLength': queue_length,
            'averageWaitingTime': avg_wait_time,
            'currentGreen': self.current_green,
            'status': 'running' if self.running else 'completed'
        }
    
    def get_final_results(self):
        """Get final simulation results"""
        total_vehicles = sum(
            self.vehicles[direction]['crossed'] 
            for direction in ['right', 'down', 'left', 'up']
        )
        
        avg_wait_time = 0
        if self.vehicle_wait_times:
            avg_wait_time = sum(self.vehicle_wait_times) / len(self.vehicle_wait_times)
        
        max_queue = max(self.queue_lengths) if self.queue_lengths else 0
        throughput = total_vehicles / self.time_elapsed if self.time_elapsed > 0 else 0
        
        total_green_time = sum(signal.total_green_time for signal in self.signals)
        green_time_utilization = (total_green_time / self.time_elapsed * 100) if self.time_elapsed > 0 else 0
        
        return {
            'simType': self.sim_type,
            'simTime': self.time_elapsed,
            'finalMetrics': {
                'totalVehicles': total_vehicles,
                'averageWaitingTime': round(avg_wait_time, 2),
                'maxQueueLength': max_queue,
                'throughput': round(throughput, 2),
                'greenTimeUtilization': round(green_time_utilization, 2),
                'averageGreenTime': round(sum(self.green_times) / len(self.green_times), 2) if self.green_times else self.default_green
            },
            'metricsHistory': self.metrics_history[-100:],  # Last 100 data points
            'queueLengthHistory': self.queue_lengths[-100:],
            'greenTimeHistory': self.green_times[-20:] if self.green_times else []
        }


class TrafficSignal:
    def __init__(self, red, yellow, green, minimum, maximum):
        self.red = red
        self.yellow = yellow
        self.green = green
        self.minimum = minimum
        self.maximum = maximum
        self.total_green_time = 0


class Vehicle:
    def __init__(self, lane, vehicle_class, direction_number, direction, will_turn, engine):
        self.lane = lane
        self.vehicle_class = vehicle_class
        self.speed = engine.speeds[vehicle_class]
        self.direction_number = direction_number
        self.direction = direction
        self.crossed = 0
        self.will_turn = will_turn
        self.turned = 0
        self.engine = engine
        
        # Simplified position tracking (we don't need actual rendering)
        self.position = 0  # Distance from start
        self.stop_position = 100  # Default stop position
        
        engine.vehicles[direction][lane].append(self)
        self.index = len(engine.vehicles[direction][lane]) - 1
    
    def move(self):
        """Simplified vehicle movement logic"""
        # Check if vehicle should move
        can_move = False
        
        # Check if signal is green for this direction
        if (self.engine.current_green == self.direction_number and 
            self.engine.current_yellow == 0):
            can_move = True
        elif self.crossed:
            can_move = True
        
        # Check queue ahead - maintain gap
        if self.index > 0:
            prev_vehicle = self.engine.vehicles[self.direction][self.lane][self.index - 1]
            if not prev_vehicle.crossed:
                gap_needed = 15  # Minimum gap between vehicles
                if prev_vehicle.position - self.position < gap_needed:
                    can_move = False
        
        if can_move:
            self.position += self.speed
            
            # Check if crossed stop line (stop position is at intersection)
            if not self.crossed and self.position >= self.stop_position:
                self.crossed = 1
                self.engine.vehicles[self.direction]['crossed'] += 1


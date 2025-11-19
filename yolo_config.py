# YOLO Traffic Management Configuration

# YOLO Model Settings
MODEL_PATH = 'yolov8n.pt'
CONFIDENCE_THRESHOLD = 0.5
DEVICE = 'cpu'  # or 'cuda' if GPU is available

# Camera Settings
CAMERA_SOURCE = 0  # 0 for webcam, or path to video file
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# Lane Detection Settings
LANE_REGIONS = {
    'right': {'bbox': (0, 200, 400, 600)},
    'down': {'bbox': (400, 0, 800, 400)},
    'left': {'bbox': (800, 200, 1200, 600)},
    'up': {'bbox': (400, 400, 800, 800)}
}

# Traffic Signal Settings
DEFAULT_GREEN_TIME = 20
DEFAULT_YELLOW_TIME = 5
DEFAULT_RED_TIME = 150
MIN_GREEN_TIME = 10
MAX_GREEN_TIME = 40

# Vehicle Time Settings
VEHICLE_TIMES = {
    'car': 2,
    'bus': 2.5,
    'truck': 2.5,
    'bike': 1,
    'motorcycle': 1
}

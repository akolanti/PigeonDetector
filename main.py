import sys
import cv2
import detect
import config
from servo import TargetingSystemController
from schema import TrackingState
from detect import PigeonTracker
from pump import PumpController

picam = detect.camera_init()
if picam is None:
    print("Exiting: camera init failed")
    sys.exit(1)

#you can define the model path in config.py
model = detect.model_init() 
if model is None:
    print("Exiting: model init failed")
    sys.exit()

pump_ctrl = PumpController()
targeting_system = TargetingSystemController(pump_ctrl)

targeting_system.initialize_servo()
state = TrackingState(
    current_pan = config.POSITION_BOTTOM_START_ANGLE,
    current_tilt = config.POSITION_TOP_START_ANGLE
)

#inject dependencies
tracker_system = PigeonTracker(model, targeting_system, state) 

try: 
    while True:
        success = tracker_system.startDetection(picam)      
        if not success or (cv2.waitKey(1) & 0xFF == ord('q')):
            break

except KeyboardInterrupt:
    print("\nUser stopped the program (Ctrl+C)")
except Exception as e: 
    print(f"\nUnexpected error: {e}")
    
finally:
    print("--- free resources ---")     
    targeting_system.shut_down()
    detect.stop_detection(picam, cv2)
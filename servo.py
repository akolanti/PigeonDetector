import board
import busio
import utils
import config
from adafruit_pca9685 import PCA9685
from adafruit_motor import servo
import math


class TargetingSystemController:
    def __init__(self, pump_ctrl):
        self.pca = None
        #this is not exactly the naming convention but i need thses to stand out
        self.topServo = None 
        self.bottomServo = None
        self.pump_control = pump_ctrl


    def setup_servo(self):
        print("Initializing I2C bus and PCA9685 driver...")
        i2c_bus = busio.I2C(board.SCL, board.SDA)
        self.pca = PCA9685(i2c_bus)
        self.pca.frequency = 50
        
        self.bottomServo = servo.Servo(
            self.pca.channels[config.SERVO_BELOW_CHANNEL], 
            min_pulse=500, max_pulse=2500
        )
        self.topServo = servo.Servo(
            self.pca.channels[config.SERVO_TOP_CHANNEL], 
            min_pulse=500, max_pulse=2500
        )
        
        # Initial position set at minimum angle
        self.bottomServo.angle = config.POSITION_BOTTOM_MIN_ANGLE
        self.topServo.angle = config.POSITION_TOP_MIN_ANGLE
        
        print(f"Servos initialized. Bottom: Ch {config.SERVO_BELOW_CHANNEL}, Top: Ch {config.SERVO_TOP_CHANNEL}")
        print(f"Set to minimum angles (Bottom: {config.POSITION_BOTTOM_MIN_ANGLE} deg, Top: {config.POSITION_TOP_MIN_ANGLE} deg).")
        
    def move_bottom_servo(self, target_angle):
        #0-180degrees movement
        if target_angle > config.POSITION_BOTTOM_MAX_ANGLE or target_angle < config.POSITION_BOTTOM_MIN_ANGLE:
            print(f"Warning: Bottom angle {target_angle:.1f} out of range ({config.POSITION_BOTTOM_MIN_ANGLE:.1f} to {config.POSITION_BOTTOM_MAX_ANGLE:.1f} degrees)")
            return
        
        if self.bottomServo is None:
            print("Error: bottomServo not initialized.")
            return
        
        print(f"Moving bottom servo to {target_angle:.1f} degrees.")
        self.bottomServo.angle = target_angle
        
    def move_top_servo(self, target_angle):
        if target_angle > config.POSITION_TOP_MAX_ANGLE or target_angle < config.POSITION_TOP_MIN_ANGLE:
            print(f"Warning: Top angle {target_angle:.1f} out of range ({config.POSITION_TOP_MIN_ANGLE:.1f} to {config.POSITION_TOP_MAX_ANGLE:.1f} degrees)")
            return
        
        if self.topServo is None:
            print("Error: topServo not initialized.")
            return
        
        print(f"Moving top servo to {target_angle:.1f} degrees.")
        self.topServo.angle = target_angle
        
    def shut_down(self):
        #Stops PWM signal and cleans up the PCA9685 driver
        if self.pca:
            self.pca.deinit()
            print("PCA9685 deinitialized. Servos stopped.")
        
        self.bottomServo = None
        self.topServo = None
        self.pca = None
        self.pump_control.shut_down()
        print(" Servo cleanup complete.")
        
    def initialize_servo(self):
        """Initializes and moves servos to their starting positions."""
        try: 
            self.setup_servo()
            
            # move bottom servo at start angle
            self.move_bottom_servo(config.POSITION_BOTTOM_START_ANGLE) 
            
            # Move top servo to its base starting position
            self.move_top_servo(config.POSITION_TOP_START_ANGLE) 
            
        except Exception as e:
            print(f"Servo initialization issue: {e}")
            
    
    def servo_control(self, target_box, annotated_frame, state):
        x1, y1, x2, y2 = target_box
        target_center_x = (x1 + x2) // 2
        target_center_y = (y1 + y2) // 2

        error_pan = config.CENTER_X - target_center_x  
        error_tilt = config.CENTER_Y - target_center_y 

        utils.draw_ui(annotated_frame, (target_center_x, target_center_y), 15, (0, 255, 0), 1, mode="crosshair")
        utils.draw_ui(annotated_frame, (config.CENTER_X, config.CENTER_Y), 5, (255, 0, 0), 1, mode="circle")
        
        # Pan Control
        if abs(error_pan) > config.DEADBAND_PIXELS:
            pan_adj = utils.sigmoidAdjustment(error_pan, config.SIGMOID_FACTOR * config.PAN_SIGMOID_FINETUNE)
            if abs(pan_adj) > 0.1: #jitter smoothing
                state.current_pan += pan_adj
                state.current_pan = max(config.POSITION_BOTTOM_MIN_ANGLE, min(config.POSITION_BOTTOM_MAX_ANGLE, state.current_pan))
                self.move_bottom_servo(state.current_pan)
        
        # Tilt Control
        if abs(error_tilt) > config.DEADBAND_PIXELS:
            tilt_adj = utils.sigmoidAdjustment(error_tilt, config.SIGMOID_FACTOR * config.TILT_SIGMOID_FINETUNE)
            if abs(tilt_adj) > 0.1: #for jitters
                state.current_tilt += tilt_adj
                state.current_tilt = max(config.POSITION_TOP_MIN_ANGLE, min(config.POSITION_TOP_MAX_ANGLE, state.current_tilt))
                self.move_top_servo(state.current_tilt)  
        
        #circular distance - idea from gemini 
        distance_from_center = math.sqrt(error_pan**2 + error_tilt**2)

        # FIRE LOGIC with Confirmation Frames
        if distance_from_center < config.SPRAY_THRESHOLD_PIXELS:
            state.strike_count += 1
            
            # Draw a visual indicator that we are "Locking On"
            color = (0, 0, 255) if state.strike_count < config.STRIKE_CONFIRMATION_FRAMES else (0, 255, 0)
            utils.draw_ui(annotated_frame, (target_center_x, target_center_y), 20, color, 5, mode="circle")
            
            if state.strike_count >= config.STRIKE_CONFIRMATION_FRAMES: # Requires 
                self.pump_control.trigger()
                state.strike_count = 0 # Reset
        else:
            state.strike_count = 0
            
    def reset_to_baseline(self, state):
        print("Target lost. Go home")
        
        state.current_pan = config.POSITION_BOTTOM_START_ANGLE
        state.current_tilt = config.POSITION_TOP_START_ANGLE
        
        self.move_bottom_servo(state.current_pan)
        self.move_top_servo(state.current_tilt)
        state.lost_object_count = 0
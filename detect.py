import cv2 
from ultralytics import YOLO
from picamera2 import Picamera2
from libcamera import controls
import time
import utils
import config

def model_init():
    model = None
    try: 
        model = YOLO(config.MODEL_PATH)
        print(f"loaded from {config.MODEL_PATH}")
    except Exception as e:
        print(f"loading model error {e}")
        
    return model

#video 
def camera_init():
    try:
        picam2 = Picamera2()
        cameraConfig = picam2.create_preview_configuration(main={"size": (config.FRAME_WIDTH, config.FRAME_HEIGHT)})
        
        picam2.configure(cameraConfig)
        picam2.set_controls({
                "AfMode": config.AfMode,          
                "LensPosition": config.LensPosition,    
                "FrameRate": config.FrameRate,        
                "AeConstraintMode": config.AeConstraintMode,     
            })
        picam2.start()
        print("Picamera2 stream started.")
        time.sleep(1) 
    except Exception as e:
        print(f"Error initializing Picamera2: {e}")
        return None
    return picam2

def stop_detection(picam2, cv2):
    picam2.stop()
    cv2.destroyAllWindows()
    print("exiting detection")

#want to call it a pigeon annhilator but restraint :)
class PigeonTracker:
    def __init__(self, model, serv, state):
        self.model = model
        self.serv = serv
        self.state = state

    def startDetection(self, picam2):
        frame = picam2.capture_array()
        if frame is None:
            return False
        
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        annotated_frame = frame.copy() 
        target_box = None
        self.state.frame_count += 1

        #the idea is to 
        # run an inference only if a pigeon is not found
        # or run once every second - inference is expensive 
        # we create a tracker to  box to track the object instead 
        
        
        run_inference = (not self.state.is_tracking) or (self.state.frame_count % config.INFERENCE_INTERVAL == 0)

        if run_inference:
            results = self.model(frame, conf=config.CONFIDENCE_THRESHOLD, classes=[1], stream=False)
            found_bird = False
            
            for r in results:
                if len(r.boxes) > 0:
                    box = r.boxes[0].xyxy[0].tolist() #x1, y1, x2, y2
                    target_box = list(map(float, box))
                    
                    self.state.tracker = cv2.legacy.TrackerKCF_create()
                    #here we convert the box co-ordinates to width and height 
                    #w = x2- x1, h = y2-y1
                    w, h = target_box[2] - target_box[0], target_box[3] - target_box[1]
                    self.state.tracker.init(frame, (target_box[0], target_box[1], w, h))
                    
                    self.state.is_tracking = True
                    found_bird = True
                    break
            
            if not found_bird:
                self.state.is_tracking = False

        elif self.state.is_tracking and self.state.tracker is not None:
            success, bbox = self.state.tracker.update(frame)
            if success:
                x, y, w, h = map(float, bbox)
                target_box = [x, y, x + w, y + h]
                utils.draw_ui(annotated_frame, (x, y), (x + w, y + h), (255, 0, 0), 2, mode="rect")
            else:
                self.state.is_tracking = False

        if target_box:
            self.state.lost_object_count = 0
            #pass on the responsibility of moving the servo to the servo controller here
            self.serv.servo_control(target_box, annotated_frame, self.state)
        else:
            
            self.state.lost_object_count += 1
            
            # Check if we should reset
            if self.state.lost_object_count >= config.MAX_LOST_FRAMES:
                self.serv.reset_to_baseline(self.state)
                self.state.is_tracking = False  
        cv2.imshow("stream", annotated_frame)
        return True

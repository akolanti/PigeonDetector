
#servo settings 
SERVO_BELOW_CHANNEL = 8  
SERVO_TOP_CHANNEL = 12

POSITION_BOTTOM_MIN_ANGLE = 0   
POSITION_BOTTOM_MAX_ANGLE = 180  
POSITION_BOTTOM_START_ANGLE = 90 

POSITION_TOP_MIN_ANGLE = 70    
POSITION_TOP_MAX_ANGLE = 180    
POSITION_TOP_START_ANGLE = 120  

MODEL_PATH = 'best.pt'
#if the model is changed then the classes parameter also needs to be altered

#detection settings - balcony
#CONFIDENCE_THRESHOLD = 0.85 

#for mobile tests 
CONFIDENCE_THRESHOLD = 0.5

INFERENCE_INTERVAL = 30

DEADBAND_PIXELS = 5
PAN_SIGMOID_FINETUNE = 1.4
TILT_SIGMOID_FINETUNE = 0.6
SIGMOID_FACTOR = 1.5
MAX_LOST_FRAMES = 90 #goes home after 3 secs

#frame settings
FRAME_WIDTH = 320
FRAME_HEIGHT = 240
CENTER_X = FRAME_WIDTH // 2
CENTER_Y = FRAME_HEIGHT // 2

AfMode=0           
LensPosition = 1.5    
FrameRate = 60        
AeConstraintMode = 1

#pump settings
SPRAY_TIME = 3     #the pump is takes less than a second for full speed 
COOLDOWN_TIME = 5.0 #heat is factor - in summer i'd move it to even 7
PUMP_PIN=17
SPRAY_THRESHOLD_PIXELS = 15 #within 15 pixel radius
STRIKE_CONFIRMATION_FRAMES = 5 #waits for 5 frames before firing
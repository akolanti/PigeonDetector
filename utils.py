import math
import cv2

#use sigmoid function for smoothness
def sigmoidAdjustment(error, adjustmentFactor):
    sensitivity = 50 
    val = 1.0 / (1.0 + math.exp(-error / sensitivity))
    
    adjustOutputFromSigmoid = val - 0.5
    return adjustmentFactor * adjustOutputFromSigmoid * 2

#credit to gemini for thinking of the 'shift' 
def draw_ui(img, p1, p2_or_radius, color, thickness=2, mode="circle"):
    """
    mode: "circle", "rect", or "crosshair"
    """
    shift = 3
    factor = 1 << shift 
    
    # Scale primary point (center or top-left)
    p1_s = (int(round(p1[0] * factor)), int(round(p1[1] * factor)))

    if mode == "circle":
        radius_s = int(round(p2_or_radius * factor))
        cv2.circle(img, p1_s, radius_s, color, thickness, lineType=cv2.LINE_AA, shift=shift)
    
    elif mode == "rect":
        p2_s = (int(round(p2_or_radius[0] * factor)), int(round(p2_or_radius[1] * factor)))
        cv2.rectangle(img, p1_s, p2_s, color, thickness, lineType=cv2.LINE_AA, shift=shift)
    
    elif mode == "crosshair":
        length = p2_or_radius # Reuse second param as line length
        length_s = int(round(length * factor))
        # Horizontal line
        cv2.line(img, (p1_s[0] - length_s, p1_s[1]), (p1_s[0] + length_s, p1_s[1]), 
                 color, thickness, lineType=cv2.LINE_AA, shift=shift)
        # Vertical line
        cv2.line(img, (p1_s[0], p1_s[1] - length_s), (p1_s[0], p1_s[1] + length_s), 
                 color, thickness, lineType=cv2.LINE_AA, shift=shift)
        


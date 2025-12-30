from dataclasses import dataclass
from typing import Optional, Any

@dataclass
class TrackingState:
    current_pan: float
    current_tilt: float
    is_tracking: bool = False
    tracker: Optional[Any] = None
    frame_count: int = 0
    strike_count: int = 0
    lost_object_count: int = 0
    
    
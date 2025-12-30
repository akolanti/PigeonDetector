import config
from gpiozero import OutputDevice
import time

class PumpController:
    def __init__(self):
        self.last_action_time = 0
        #keep it private
        self.__pump = OutputDevice(config.PUMP_PIN, active_high=False, initial_value=False)
        
    def __fire(self):
        try:
            print("!!! FIRING !!!")
            self.__pump.on()
            time.sleep(config.SPRAY_TIME)
            self.__pump.off()
            print("Target cleared (hehe). Entering cooldown.")
        except Exception as e:
            self.__pump.off() 
            print(f"Error during spray: {e}")
        finally:
            self.last_action_time = time.time()
    
    def trigger(self):
        current_time = time.time()
        if (current_time - self.last_action_time) >= config.COOLDOWN_TIME:
            print("Target Locked")
            self.__fire()
            self.last_action_time = current_time
        else :
            print("in cool down")

    def shut_down(self):
        self.__pump.off()
        self.__pump.close()
        print("pump shut down")
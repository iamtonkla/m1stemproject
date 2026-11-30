from machine import Pin, PWM
from modules.error import MachineError
import time

class Motor:
    #BTS7960
    def __init__(self, rpwm: int, RenPin: int, LenPin: int, freq = 1000):
        self.ren = Pin(RenPin, Pin.OUT, value = 0)
        self.len = Pin(LenPin, Pin.OUT, value = 0)
        self.pwm = PWM(Pin(rpwm), freq = freq, duty_u16 = 0)
    def SetSpeed (self, PowerPercent: int):
        if PowerPercent < 0 or PowerPercent > 100:
            self.ren.value(0)
            self.len.value(0)
            self.pwm.duty_u16(0)
            time.sleep_ms(20)
            raise MachineError(module = "Motor", reason = "Expect PowerPercent as an integer between 0 - 100 instead got", value = PowerPercent)
        
    
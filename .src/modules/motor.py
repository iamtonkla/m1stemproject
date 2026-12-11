from machine import Pin, PWM # type: ignore
from modules.error import MachineError
import asyncio
import time # type: ignore

class Motor:
    #BTS7960
    CurrentSpeed = 0
    def __init__(self, rpwm: int, RenPin: int, LenPin: int, lefreq = 22500):
        self.ren = Pin(RenPin, Pin.OUT, value = 0)
        self.len = Pin(LenPin, Pin.OUT, value = 0)
        self.lefreq = lefreq
        self.pwm = PWM(Pin(rpwm), freq = lefreq, duty_u16 = 0)
    async def SetSpeed (self, PowerPercent: int):
        if PowerPercent < 0 or PowerPercent > 100:
            self.CurrentSpeed = 0
            self.ren.value(0)
            self.len.value(0)
            self.pwm.duty_u16(0)
            time.sleep_ms(20)
            raise MachineError(module = "Motor", reason = "Expect PowerPercent as an integer between 0 - 100 instead got", value = PowerPercent)
        elif PowerPercent == 0:
                    self.ren.value(0)
                    self.len.value(0)
                    self.pwm.duty_u16(0)
                    self.CurrentSpeed = 0
        elif PowerPercent < 15:
            raise MachineError(module = "Motor", reason = "For efficient use motor speed should be more than 15%", value = PowerPercent)
        else:
            self.ren.value(1)
            self.len.value(1)
            self.pwm.freq(self.lefreq)
            while self.CurrentSpeed != PowerPercent:
                if self.CurrentSpeed < PowerPercent:
                    if self.CurrentSpeed == 0:
                        self.pwm.duty_u16(35 * 65535 // 100)
                        await asyncio.sleep_ms(60)
                        self.CurrentSpeed = 15
                        self.pwm.duty_u16(15 * 65535 // 100)
                    else:
                        await asyncio.sleep_ms(10)
                        self.CurrentSpeed += 1
                        self.pwm.duty_u16(self.CurrentSpeed * 65535 // 100)
                elif self.CurrentSpeed > PowerPercent:
                    await asyncio.sleep_ms(5)
                    self.CurrentSpeed -= 1
                    self.pwm.duty_u16(self.CurrentSpeed * 65535 // 100)
    def EmerStop(self):
        asyncio.run(self.SetSpeed(0))
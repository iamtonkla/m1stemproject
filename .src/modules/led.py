from machine import Pin # type: ignore
import asyncio
from modules.error import MachineError

class Led:
    def __init__(self, R_Pin: int, Y_Pin: int, G_Pin: int):
        self.red = Pin(R_Pin, Pin.OUT)
        self.yellow = Pin(Y_Pin, Pin.OUT)
        self.green = Pin(G_Pin, Pin.OUT)
    async def control(self, usage: list):
        AllowedValue = (0, 1)
        for status in usage:
            if len(status) != 4 :
                self.red.value(1)
                raise MachineError(module = "LED", reason = "Expect rStat, yStat, gStat, WaitTime instead got", value = status)
            elif rStat not in AllowedValue or yStat not in AllowedValue or gStat not in AllowedValue:
                self.red.value(1)
                raise MachineError(module = "LED", reason = "Expect rStat, yStat, gStat as 1 or 0, instead got", value = status)
            else:
                self.red.value(rStat)
                self.yellow.value(yStat)
                self.green.value(gStat)
                await asyncio.sleep(WaitTime)
            rStat, yStat, gStat, WaitTime = status
from machine import Pin
import asyncio
from modules.error import MachineError

class Led:
    def __init__(self, R_Pin: int, Y_Pin: int, G_Pin: int):
        self.red = Pin(R_Pin, Pin.OUT)
        self.yellow = Pin(Y_Pin, Pin.OUT)
        self.green = Pin(G_Pin, Pin.OUT)
    async def control(self, status: list, WaitTime: float = 0.5):
        AllowedValue = (0, 1)
        for item in status:
            if len(item) != 3 or not all(v in AllowedValue for v in item):
                raise MachineError(
                    module="LED",
                    reason="Expect status as a list of 3 1s and 0s instead got",
                    value=status
            )
            rStat, yStat, gStat = item
            self.red.value(rStat)
            self.yellow.value(yStat)
            self.green.value(gStat)
            await asyncio.sleep(WaitTime)
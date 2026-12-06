from machine import Pin, UART
from modules.error import MachineError
from modules.pms5003 import PMS5003
import asyncio

class Sensor:
    def __init__(self, TxPin: int, RxPin: int, ResetPin: int,id = 2, baudrate = 9600):
        self.uart = UART(id, baudrate=baudrate, tx=Pin(TxPin), rx=Pin(RxPin), rxbuf=1024)
        self.pms = PMS5003(
                uart = self.uart,
                pin_reset = Pin(ResetPin),
                pin_enable = None,
                mode = "active"
        )
    async def ReadData(self):
        while not self.pms.data_available():
            await asyncio.sleep_ms(50)
        try:
            read = self.pms.read()
        except RuntimeError as err:
            raise MachineError(module="sensor", reason=str(err), value=None)
        data = []
        data.append(read.pm_ug_per_m3(2.5))
        data.append(read.pm_ug_per_m3(10))
        return data
    def flush(self):
        while self.uart.any():
            self.uart.read(self.uart.any())
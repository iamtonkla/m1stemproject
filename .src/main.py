from modules.buzzer import Buzzer
from modules.display import Display
from modules.motor import Motor
from modules.error import MachineError
from modules.led import Led
from modules.sensor import Sensor
import asyncio
import time

buzzer = Buzzer(pin = 26)
time.sleep_ms(10)
oled = Display(SDA = 21, SCL = 22)
time.sleep_ms(10)
motor = Motor(rpwm=13, RenPin=19, LenPin=23)
time.sleep_ms(10)
led = Led(R_Pin = 14, Y_Pin = 27,G_Pin = 25)
time.sleep_ms(10)
sensor = Sensor(TxPin = 17, RxPin = 16, ResetPin = 18)

async def welcome():
    await asyncio.gather(
        oled.welcomeling(32, 8, 64, 48, "assets/logo.bin", 5.7),
        buzzer.EasyPlay([("C4", 0.5, 0.01), ("C4", 0.5, 0.01), ("G4", 0.5, 0.01), ("G4", 0.5, 0.01), ("A4", 0.5, 0.01), ("A4", 0.5, 0.01), ("G4", 0.5, 0.01)]),
        led.control([(1, 0, 0, 0.5), (0, 1, 0, 0.5), (0, 0, 1, 0.5), (1, 1, 1, 0.5)]),
        sensor.flush()
    )
async def main():
    await welcome()
    await asyncio.sleep_ms(10)
    await motor.SetSpeed(20)
    while True:
        pm25, pm10 = await sensor.ReadData()
        oled.status_screen(
            aqi=0,
            status="TEST",
            pm25=pm25,
            pm10=pm10,
            fan_pct=0,
            filter_pct=100
        )
        await asyncio.sleep_ms(100)

try:
    asyncio.run(main())
except MachineError as err:                                                                                                    
    motor.EmerStop()
    err.save()
    oled.fatal_screen(err.module)
    asyncio.run(buzzer.EasyPlay([("C5", 0.3, 0.01), ("C5", 0.3, 0.01), ("C5", 0.3, 0.01),]))
    raise
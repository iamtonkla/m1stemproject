from modules.buzzer import Buzzer
from modules.display import Display
from modules.motor import Motor
from modules.error import MachineError
from modules.led import Led
import asyncio
import time

buzzer = Buzzer(pin = 13)
time.sleep_ms(50)
oled = Display(SDA = 21, SCL = 22)
time.sleep_ms(50)
motor = Motor(rpwm=25, RenPin=26, LenPin=17)
time.sleep_ms(50)
led = Led(R_Pin = 16, Y_Pin = 27,G_Pin = 14)

async def welcome():
    await asyncio.gather(
        oled.welcomeling(32, 8, 64, 48, "assets/logo.bin", 5.7),
        buzzer.EasyPlay([("C4", 0.5, 0.01), ("C4", 0.5, 0.01), ("G4", 0.5, 0.01), ("G4", 0.5, 0.01), ("A4", 0.5, 0.01), ("A4", 0.5, 0.01), ("G4", 0.5, 0.01)]),
        led.control([(1, 0, 0, 0.5), (0, 1, 0, 0.5), (0, 0, 1, 0.5), (1, 1, 1, 0.5)])

    )
async def main():
    await welcome()
    await asyncio.sleep(1)
    print("I saw the sign")

try:
    asyncio.run(main())
except MachineError as err:
    motor.SetSpeed(0)
    err.save()
    oled.fatal_screen(err.module)
    asyncio.run(buzzer.EasyPlay([("C5", 0.3, 0.01), ("C5", 0.3, 0.01), ("C5", 0.3, 0.01),]))
    raise
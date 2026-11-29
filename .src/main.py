from modules.buzzer import Buzzer
from modules.display import Display
import uasyncio as asyncio

buzzer = Buzzer(13)
oled = Display(21, 22)

async def welcome():
    oled.welcomeling(32, 8, 64, 48, "assets/logo.bin")
    await buzzer.EasyPlay([("C4", 0.5, 0.01), ("C4", 0.5, 0.01), ("G4", 0.5, 0.01), ("G4", 0.5, 0.01), ("A4", 0.5, 0.01), ("A4", 0.5, 0.01), ("G4", 0.5, 0.01)])
asyncio.run(welcome())    

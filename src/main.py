from modules.buzzer import Buzzer
from modules.display import Display
from modules.motor import Motor
from modules.error import MachineError
from modules.led import Led
from modules.sensor import Sensor
from controller.math import Math
from controller.remote import Remote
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
sensor = Sensor(TxPin = 17, RxPin = 16)
remote = Remote()

async def welcome():
    await asyncio.gather(
        oled.welcomeling(32, 8, 64, 48, "assets/logo.bin", 5.7),
        buzzer.EasyPlay([("C4", 0.5, 0.01), ("C4", 0.5, 0.01), ("G4", 0.5, 0.01), ("G4", 0.5, 0.01), ("A4", 0.5, 0.01), ("A4", 0.5, 0.01), ("G4", 0.5, 0.01)]),
        led.control([(1, 0, 0, 0.5), (0, 1, 0, 0.5), (0, 0, 1, 0.5), (1, 1, 1, 0.5)]),
        return_exceptions=False
    )
    sensor.flush()
async def main():
    await welcome()
    await asyncio.sleep_ms(10)
    await motor.SetSpeed(20)
    TempPm25, TempPm10 = None, None
    while TempPm25 is None or TempPm10 is None:
        TempPm25, TempPm10 = await sensor.ReadData()
        await asyncio.sleep_ms(200)
    math = Math({
        "PM2.5": TempPm25,
        "PM10": TempPm10,
        "Speed": motor.CurrentSpeed,
        "Mode": 0,
        "Health": 100
    })
    asyncio.create_task(remote.STAConnect())
    UniversalCounter = 0
    FirstReach = True
    ReceivedData = None
    while True:
        PM25, PM10 = await sensor.ReadData()
        if PM25 is not None and PM10 is not None:
            math.InputUpdate({
                "PM2.5": PM25,
                "PM10": PM10,
                "Speed": motor.CurrentSpeed,
                "Mode": int(ReceivedData.get("v4", 0)) if ReceivedData else 0,
                "Health": float(ReceivedData.get("v6") or 100) if ReceivedData else None

            })
            Out = math.RequestData()
            await motor.SetSpeed(Out.get("Speed", 0))
            oled.status_screen(
                aqi=Out.get("AQI", 0),
                status="Good" if Out.get("LED") == "Green" else "Moderate" if Out.get("LED") == "Yellow" else "Poor",
                pm25=Out.get("PM2.5", 0),
                pm10=Out.get("PM10", 0),
                fan_pct=motor.CurrentSpeed,
                filter_pct=int(Out.get("Health", 0))
            )
            if Out.get("LED") == "Green":
                await led.control([(0, 0, 1, 0.1)])
            elif Out.get("LED") == "Yellow":
                await led.control([(0, 1, 0, 0.1)])
            else:
                await led.control([(1, 0, 0, 0.1)])
            if remote.CheckConnection():
                if UniversalCounter % 40 == 0 or FirstReach == True:
                    if FirstReach:
                        ReceivedData = await remote.GetData() or None
                        FirstReach = False
                    ReturnStatus = await remote.UpdateData({
                        "PM2.5": Out.get("PM2.5", 0),
                        "PM10": Out.get("PM10", 0),
                        "AQI": Out.get("AQI", 0),
                        "STATUS": "Good" if Out.get("LED") == "Green" else "Moderate" if Out.get("LED") == "Yellow" else "Poor",
                        "HEALTH": Out.get("Health")
                    })
                    ReceivedData = await remote.GetData() or None
                    print("BLYNK!")
                    print(ReturnStatus)
                    FirstReach = False
        UniversalCounter += 1
        await asyncio.sleep(0.5)

try:
    asyncio.run(main())
except MachineError as err:                                                                                                    
    motor.EmerStop()
    err.save()
    oled.fatal_screen(err.module)
    asyncio.run(buzzer.EasyPlay([("C5", 0.3, 0.01), ("C5", 0.3, 0.01), ("C5", 0.3, 0.01),]))
    raise
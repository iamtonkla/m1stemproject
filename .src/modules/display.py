from machine import Pin, SoftI2C # type: ignore
import ssd1306 #type:ignore
import asyncio
import framebuf # type: ignore

class Display:
    def __init__(self, SDA: int, SCL: int, width = 128, height = 64, freq = 400000):
        i2c = SoftI2C(scl=Pin(SCL), sda=Pin(SDA), freq=freq)
        self.oled = ssd1306.SSD1306_I2C(width, height, i2c)
        self.oled.fill(0)
        self.oled.show()
    def clear(self):
        self.oled.fill(0)
        self.oled.show()
    async def welcomeling(self, x: int, y: int, width: int, height: int, filepath: str, WaitTime: float):
        expected = (width * height) // 8
        with open(filepath, "rb") as f:
            data = bytearray(f.read())
        if len(data) < expected:
            print(f"Bitmap error: got {len(data)}B, expected {expected}B")
            return
        fb = framebuf.FrameBuffer(data, width, height, framebuf.MONO_HLSB)
        self.oled.blit(fb, x, y)
        self.oled.show()
        await asyncio.sleep(WaitTime)
        self.clear()
    def fatal_screen(self, module: str = ""):
        self.oled.fill(0)
        self.oled.text("FATAL:", 0, 12, 1)
        self.oled.text("see error.log", 0, 28, 1)
        if module:
            self.oled.text(f"[{module}]", 0, 46, 1)
        self.oled.show()
    def status_screen(self, aqi: int, status: str, pm25: int, pm10: int, fan_pct: int, filter_pct: int):
        self.oled.fill(0)
        self.oled.text(f"AQI:{aqi} {status}", 0, 0, 1)
        self.oled.hline(0, 11, 128, 1)
        self.oled.text(f"PM2.5: {pm25} ug/m3", 0, 18, 1)
        self.oled.text(f"PM10 : {pm10} ug/m3", 0, 30, 1)
        self.oled.hline(0, 44, 128, 1)
        self.oled.text(f"Fan:{fan_pct}% HEPA:{filter_pct}%", 0, 50, 1)
        self.oled.show()
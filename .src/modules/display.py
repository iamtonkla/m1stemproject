from machine import Pin, SoftI2C
import ssd1306 #type:ignore
import asyncio
import framebuf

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
    
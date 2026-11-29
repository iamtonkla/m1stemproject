from machine import Pin, SoftI2C
import ssd1306 #type:ignore
import uasyncio
import framebuf

class Display:
    def __init__(self, SDA: int, SCL: int, width = 128, height = 64, freq = 400000):
        i2c = SoftI2C(scl=Pin(SCL), sda=Pin(SDA), freq=freq)
        self.oled = ssd1306.SSD1306_I2C(width, height, i2c)
    async def clear(self):
        await self.oled.display.fill(0)
    def welcomeling(self, x: int, y: int, width: int, height: int, filepath: str):
        expected = (width * height) // 8
        with open(filepath, "rb") as f:
            data = bytearray(f.read())
        if len(data) < expected:
            print(f"Bitmap error: got {len(data)}B, expected {expected}B")
            return
        fb = framebuf.FrameBuffer(data, width, height, framebuf.MONO_HLSB)
        self.oled.blit(fb, x, y)
        self.oled.show()
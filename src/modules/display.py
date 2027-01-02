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
        pct = max(0, min(100, int(filter_pct)))
        self.oled.rect(3, 1, 7, 13, 1)
        for py in (3, 6, 9, 11):
            self.oled.hline(5, py, 3, 1)
        for px, py in ((0, 3), (1, 5), (0, 7), (1, 9), (0, 11)):
            self.oled.pixel(px, py, 1)

        self.oled.text(f"HEPA:{pct}%", 13, 0, 1)
        self.oled.rect(13, 9, 72, 6, 1)
        bar_w = int(pct * 68 / 100)
        if bar_w > 0:
            self.oled.fill_rect(15, 11, bar_w, 2, 1)
        wifi_ok = False
        try:
            import network  # type: ignore
            wifi_ok = network.WLAN(network.STA_IF).isconnected()
        except Exception:
            pass
        self.oled.hline(115, 1, 9, 1)
        self.oled.hline(113, 2, 3, 1)
        self.oled.hline(123, 2, 3, 1)
        self.oled.pixel(112, 3, 1)
        self.oled.pixel(126, 3, 1)
        self.oled.hline(116, 5, 7, 1)
        self.oled.hline(114, 6, 2, 1)
        self.oled.hline(123, 6, 2, 1)
        self.oled.hline(117, 8, 5, 1)
        self.oled.pixel(116, 9, 1)
        self.oled.pixel(122, 9, 1)
        self.oled.fill_rect(118, 11, 3, 2, 1)
        if not wifi_ok:
            self.oled.line(112, 1, 126, 13, 1)
        pm_str = str(int(round(pm25)))
        sx = 3 if len(pm_str) <= 3 else 2
        sy = 4
        step = sx * 8
        num_w = len(pm_str) * step - sx
        total_w = num_w + 5 + 40
        start_x = max(0, (128 - total_w) // 2)
        glyph = framebuf.FrameBuffer(bytearray(8), 8, 8, framebuf.MONO_HLSB)
        for idx, ch in enumerate(pm_str):
            glyph.fill(0)
            glyph.text(ch, 0, 0, 1)
            gx = start_x + idx * step
            for py in range(8):
                for px in range(8):
                    if glyph.pixel(px, py):
                        self.oled.fill_rect(gx + px * sx, 19 + py * sy, sx, sy, 1)
        unit_x = start_x + num_w + 5
        self.oled.text("PM2.5", unit_x, 20, 1)
        self.oled.text("ug/m3", unit_x, 30, 1)
        self.oled.text(f"F:{int(fan_pct)}%", unit_x, 40, 1)

        left_txt = f"AQI:{int(round(aqi))}"
        st_up = str(status).upper()
        right_txt = f"AIR:{st_up}" if len(st_up) <= 4 else st_up
        pad = 2 if (len(left_txt) + len(right_txt)) * 8 + 11 <= 128 else 1
        gap = 5 if pad == 2 else 3
        lw = len(left_txt) * 8 + pad * 2 - 1
        rw = len(right_txt) * 8 + pad * 2 - 1
        bx = max(0, (128 - (lw + gap + rw)) // 2)
        self.oled.fill_rect(bx, 52, lw, 11, 1)
        self.oled.text(left_txt, bx + pad, 54, 0)
        self.oled.vline(bx + lw + gap // 2, 52, 11, 1)
        rx = bx + lw + gap
        self.oled.fill_rect(rx, 52, rw, 11, 1)
        self.oled.text(right_txt, rx + pad, 54, 0)
        self.oled.show()
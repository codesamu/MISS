"""GPIO numbers use BCM numbering. Each driver releases only its own resources."""

import time
from contextlib import ExitStack, closing

from gpiozero import DigitalInputDevice, DigitalOutputDevice
from smbus import SMBus
from spidev import SpiDev


class FT6336U:
    def __init__(self, resources: ExitStack):
        self.bus = resources.enter_context(closing(SMBus(1)))
        self.reset = resources.enter_context(DigitalOutputDevice(17, initial_value=False))
        self.interrupt = resources.enter_context(DigitalInputDevice(4, pull_up=True))
        time.sleep(0.001)
        self.reset.on()
        time.sleep(0.05)
        self.points = []
        self.errors = 0
        self.read_touch_data()

    def read_touch_data(self):
        self.points = []
        try:
            count = self.bus.read_byte_data(0x38, 0x02) & 0x0F
            if count == 1:
                a, b, c, d = self.bus.read_i2c_block_data(0x38, 0x03, 4)
                x, y = ((a & 15) << 8) | b, ((c & 15) << 8) | d
                if x < 320 and y < 480:
                    self.points = [{"x": 319 - x, "y": y}]
            self.errors = 0
        except OSError as exc:
            self.errors += 1
            if self.errors >= 5:
                raise RuntimeError("FT6336U antwortet nicht auf I²C-1, Adresse 0x38.") from exc

    def get_touch_xy(self):
        return len(self.points), self.points


class ST7796:
    # Register sequence from the project's display-cam-gui/st7796.py.
    INIT = (
        (0x36, 0x48), (0x3A, 0x05), (0xF0, 0xC3), (0xF0, 0x96),
        (0xB4, 0x01), (0xB7, 0xC6), (0xC0, 0x80, 0x45), (0xC1, 0x13),
        (0xC2, 0xA7), (0xC5, 0x0A),
        (0xE8, 0x40, 0x8A, 0x00, 0x00, 0x29, 0x19, 0xA5, 0x33),
        (0xE0, 0xD0, 0x08, 0x0F, 0x06, 0x06, 0x33, 0x30, 0x33,
         0x47, 0x17, 0x13, 0x13, 0x2B, 0x31),
        (0xE1, 0xD0, 0x0A, 0x0B, 0x09, 0x09, 0x07, 0x2F, 0x33,
         0x47, 0x38, 0x15, 0x16, 0x2C, 0x32),
        (0xF0, 0x3C), (0xF0, 0x69), (0x21,), (0x11,),
    )

    def __init__(self, resources: ExitStack):
        reset = resources.enter_context(DigitalOutputDevice(27, initial_value=True))
        self.dc = resources.enter_context(DigitalOutputDevice(25, initial_value=True))
        self.light = resources.enter_context(DigitalOutputDevice(18, initial_value=False))
        self.SPI = resources.enter_context(closing(SpiDev()))
        self.SPI.open(0, 0)
        self.SPI.max_speed_hz = 40_000_000
        self.SPI.mode = 0
        time.sleep(0.01)
        reset.off()
        time.sleep(0.01)
        reset.on()
        time.sleep(0.01)
        self.command(0x11)
        time.sleep(0.12)
        for opcode, *values in self.INIT:
            self.command(opcode)
            for value in values:
                self.data(value)
        time.sleep(0.1)
        self.command(0x29)
        self.light.on()

    def command(self, value):
        self.dc.off()
        self.SPI.writebytes([value])

    def data(self, value):
        self.dc.on()
        self.SPI.writebytes([value])

    def set_windows(self, x1, y1, x2, y2, horizontal=1):
        for opcode, start, end in ((0x2A, x1, x2), (0x2B, y1, y2)):
            self.command(opcode)
            self.dc.on()
            self.SPI.writebytes([start >> 8, start & 255, end >> 8, end & 255])
        self.command(0x2C)

    def digital_write(self, pin, value):
        if pin != 25:
            raise ValueError("Unbekannter LCD-Datenpin")
        self.dc.value = value

    def spi_writebyte(self, data):
        self.SPI.writebytes(data)

    def close(self):
        self.light.off()

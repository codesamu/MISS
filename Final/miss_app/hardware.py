"""Pi hardware bindings. Importing the module does not claim GPIOs."""

from contextlib import ExitStack, contextmanager
import os
import shutil
import threading
import time

from PIL import Image, ImageDraw

from .app import EventLog, run
from .camera import MjpegCamera
from .config import PROJECT
from .display import DamageDisplay, LatestDisplay
from .servos import TILT_PIN, TiltServo, TimedSorter
from .view import font, loading
from .vision import BackgroundVision, plate_bounds, predict


def load_detector(config):
    if not config.model_path.is_file():
        raise FileNotFoundError(f"Modell fehlt: {config.model_path}")
    import torch
    from ultralytics import YOLO

    torch.set_num_threads(min(4, os.cpu_count() or 1))
    detector = YOLO(str(config.model_path))
    if detector.task != "detect":
        raise ValueError("MISS benötigt ein Modell zur Objekterkennung.")
    names = detector.names
    labels = {n.strip() for n in (names.values() if isinstance(names, dict) else names)}
    if set(config.routes) != labels:
        raise ValueError(f"Sortierziele in config.json passen nicht zu den Modellklassen {sorted(labels)}.")
    # First inference initializes PyTorch before the camera timeout starts.
    predict(detector, Image.new("RGB", (640, 480)), config)
    print(f"CPU-Test erfolgreich: {config.model_path.name}, {', '.join(sorted(labels))}, "
          f"Plattenausschnitt bei 640×480: {plate_bounds(640, 480)}", flush=True)
    print(f"Erkennung ab {config.presence_confidence:.0%}, "
          f"Sortierfreigabe ab {config.sort_confidence:.0%}", flush=True)
    return detector


def check_pi():
    import gpiozero
    import lgpio
    import smbus
    import spidev

    if not callable(getattr(lgpio, "tx_servo", None)):
        raise RuntimeError("Die installierte lgpio-Version unterstützt tx_servo nicht.")
    for path in ("/dev/spidev0.0", "/dev/i2c-1", "/dev/gpiochip0"):
        if not os.access(path, os.R_OK | os.W_OK):
            raise RuntimeError(f"{path} fehlt oder ist nicht zugänglich. SPI, I²C und Berechtigungen prüfen.")
    if not shutil.which("rpicam-vid"):
        raise RuntimeError("rpicam-vid fehlt. Bitte install.sh ausführen.")
    with ExitStack() as resources:
        open_camera(resources)
        print("Gerätedateien zugänglich. Servos unberührt.")


def open_camera(resources):
    camera = MjpegCamera(640, 480, 30, "1296:972:10")
    resources.callback(camera.close)
    camera.start()
    frame = camera.latest(timeout=10)
    if frame is None or camera.failed():
        raise RuntimeError("Kein Kamerabild. " + camera.failure_reason())
    print(f"Kamerabild {frame.image.size}, Plattenausschnitt {plate_bounds(*frame.image.size)}", flush=True)
    return camera


@contextmanager
def loading_animation(display):
    stop = threading.Event()

    def animate():
        while not stop.is_set():
            try:
                display.show_image(loading(time.monotonic()))
            except RuntimeError:
                return
            stop.wait(1 / 20)

    thread = threading.Thread(target=animate, name="miss-startup", daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()


def open_tilt_servo(resources, config):
    import lgpio

    # Raspberry Pi 4: claim only GPIO 20. The display and rotation servo
    # continue using GPIO Zero on their own lines.
    handle = lgpio.gpiochip_open(0)
    if handle < 0:
        raise RuntimeError(f"gpiochip0 konnte nicht geöffnet werden ({handle}).")
    resources.callback(lgpio.gpiochip_close, handle)
    if lgpio.gpio_claim_output(handle, TILT_PIN, 0) < 0:
        raise RuntimeError(f"GPIO {TILT_PIN} konnte nicht reserviert werden.")
    resources.callback(lgpio.gpio_free, handle, TILT_PIN)

    def write_us(pulse):
        result = lgpio.tx_servo(handle, TILT_PIN, pulse, 50)
        if result < 0:
            raise RuntimeError(f"Kippservo GPIO {TILT_PIN}: lgpio-Fehler {result}")
        print(f"Kippservo GPIO {TILT_PIN} | Sollwert {pulse} µs", flush=True)

    servo = TiltServo(write_us, config.tilt_fraction)
    resources.callback(servo.detach)
    return servo


class InactiveServo:
    """Same timing as the real cycle, without opening either actuator pin."""

    value = None

    def detach(self):
        self.value = None


class TestDisplay:
    def __init__(self, display):
        self.display = display

    def show_image(self, image):
        image = image.copy()
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((156, 10, 324, 42), radius=12, fill="#fdd57b")
        draw.text((240, 26), "TEST · Servos aus", font=font(15, True), fill="#10272a", anchor="mm")
        self.display.show_image(image)


def run_hardware(config, dry_run=False):
    from .drivers import FT6336U, ST7796

    with ExitStack() as resources:
        touch = FT6336U(resources)
        lcd = LatestDisplay(DamageDisplay(ST7796(resources)))
        resources.callback(lcd.close)
        with loading_animation(lcd):
            detector = load_detector(config)
            camera = open_camera(resources)
        if lcd.error:
            raise RuntimeError("Displayübertragung fehlgeschlagen") from lcd.error

        vision = BackgroundVision(camera, detector, config, owns_camera=False)
        resources.callback(vision.close)
        if dry_run:
            config.show_plate = True
            lcd = TestDisplay(lcd)
            horizontal, vertical = InactiveServo(), InactiveServo()
        else:
            from gpiozero import Servo
            horizontal = resources.enter_context(Servo(16, initial_value=None))
            vertical = open_tilt_servo(resources, config)
        sorter = TimedSorter(horizontal, vertical, config)
        resources.callback(sorter.cancel)
        log_file = "test.jsonl" if dry_run else "feedback.jsonl"
        log = EventLog(PROJECT / "data" / log_file, simulated=dry_run)
        run(lcd, touch, vision, sorter, config, log, diagnostics=dry_run)

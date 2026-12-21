"""Background camera/inference worker. The UI and servo timer never wait for YOLO."""

from dataclasses import dataclass
import queue
import threading
import time

from .core import Detection


# Match YOLO/train.py --plate-crop. The sorting area is a separate, smaller
# rectangle in full-frame coordinates, used by Workflow and the display.
PLATE_CROP = (204, 72, 1068, 936)


def plate_bounds(width, height):
    if width * 3 != height * 4 or width <= 0:
        raise ValueError("Das Plattenmodell benötigt ein Kamerabild im Format 4:3.")
    return tuple(round(v * width / 1296) for v in PLATE_CROP)


@dataclass
class Observation:
    frame: object
    detections: list
    captured_at: float
    sequence: int


def predict(detector, image, config):
    bounds = plate_bounds(*image.size)
    crop = image.crop(bounds)
    result = detector.predict(crop, conf=config.presence_confidence, imgsz=640,
                              device="cpu", verbose=False, save=False)[0]
    detections = []
    if result.boxes is not None:
        for box in result.boxes:
            name = result.names[int(box.cls.item())].strip()
            xy = box.xyxy[0].tolist()
            # Ultralytics returns pixels relative to the crop, not to imgsz.
            normalized = tuple((value + bounds[i % 2]) / image.size[i % 2]
                               for i, value in enumerate(xy))
            detections.append(Detection(name, float(box.conf.item()), normalized))
    return detections


class BackgroundVision:
    def __init__(self, camera, detector, config, *, owns_camera=True):
        self.camera, self.detector, self.config = camera, detector, config
        self.owns_camera = owns_camera
        self._queue = queue.Queue(maxsize=1)
        self._requests = queue.SimpleQueue()
        self._stop = threading.Event()
        self.error = None
        self._thread = None

    def start(self):
        if self.owns_camera:
            self.camera.start()
        self._thread = threading.Thread(target=self._run, name="miss-inference", daemon=True)
        self._thread.start()
        self.request_next()

    def request_next(self, *, after=float("-inf")):
        """Allow one prediction only after the previous result has been handled."""
        self._requests.put(after)

    def _fresh_frame(self, after, timeout):
        deadline = time.perf_counter() + timeout
        while not self._stop.is_set():
            frame = self.camera.latest(timeout=0.1)
            if frame is not None and frame.captured_at > after:
                return frame
            if self.camera.failed():
                raise RuntimeError("Kameraprozess beendet: " + self.camera.failure_reason())
            if time.perf_counter() > deadline:
                raise RuntimeError("Kamera liefert keine aktuellen Bilder.")
        return None

    def _run(self):
        sequence = 0
        try:
            while not self._stop.is_set():
                # Never start another prediction speculatively: this result
                # may trigger the first servo pulse on the UI thread.
                after = self._requests.get()
                if after is None:
                    return
                frame = self._fresh_frame(after, 10 if sequence else 15)
                if frame is None or self._stop.is_set():
                    return
                source = frame.image.convert("RGB")
                detections = predict(self.detector, source, self.config)
                sequence += 1
                self._queue.put_nowait(Observation(source, detections, frame.captured_at, sequence))
        except Exception as error:
            self.error = error

    def latest(self):
        try:
            return self._queue.get_nowait()
        except queue.Empty:
            return None

    def close(self):
        self._stop.set()
        self._requests.put(None)
        if self.owns_camera:
            self.camera.close()
        if self._thread and self._thread.is_alive():
            self._thread.join()

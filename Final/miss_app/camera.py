"""Raspberry Pi MJPEG camera from capture-photos, independent of the collector UI."""
from __future__ import annotations

import io
import queue
import re
import shutil
import subprocess
import threading
import time
from collections import deque
from dataclasses import dataclass

from PIL import Image


@dataclass(frozen=True)
class CameraFrame:
    image: Image.Image
    captured_at: float


class MjpegCamera:
    """Liest einzelne JPEG-Frames aus einem rpicam-vid-MJPEG-Stream."""

    def __init__(
        self,
        width: int,
        height: int,
        framerate: int,
        sensor_mode: str,
    ) -> None:
        self.width = width
        self.height = height
        self.framerate = framerate
        self.sensor_mode = sensor_mode
        self.frames: queue.Queue[tuple[float, bytes]] = queue.Queue(maxsize=2)
        self.process: subprocess.Popen[bytes] | None = None
        self.reader_thread: threading.Thread | None = None
        self.stop_event = threading.Event()
        self._errors = deque(maxlen=6)
        self._stderr_thread = None

    def start(self) -> None:
        executable = shutil.which("rpicam-vid")
        if executable is None:
            raise RuntimeError("rpicam-vid wurde nicht gefunden.")

        command = [
            executable,
            "--timeout", "0",
            "--codec", "mjpeg",
            "--output", "-",
            "--width", str(self.width),
            "--height", str(self.height),
            "--framerate", str(self.framerate),
            "--mode", self.sensor_mode,
            "--nopreview",
        ]
        self.process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        # Drain diagnostics continuously so a full stderr pipe cannot block video.
        self._stderr_thread = threading.Thread(target=self._read_errors, daemon=True)
        self._stderr_thread.start()
        self.reader_thread = threading.Thread(
            target=self._read_frames,
            name="camera-reader",
            daemon=True,
        )
        self.reader_thread.start()

    def _read_errors(self):
        for line in self.process.stderr:
            self._errors.append(re.sub(r"\x1b\[[0-9;]*m", "", line.decode(errors="replace").strip()))

    def _publish(self, jpeg: bytes) -> None:
        # Drain the camera continuously, but decode only when a consumer asks.
        frame = (time.perf_counter(), jpeg)

        if self.frames.full():
            try:
                self.frames.get_nowait()
            except queue.Empty:
                pass
        try:
            self.frames.put_nowait(frame)
        except queue.Full:
            pass

    def _read_frames(self) -> None:
        if self.process is None or self.process.stdout is None:
            return

        buffer = bytearray()
        while not self.stop_event.is_set():
            chunk = self.process.stdout.read1(65536)
            if not chunk:
                break
            buffer.extend(chunk)

            while True:
                start = buffer.find(b"\xff\xd8")
                if start < 0:
                    if len(buffer) > 1:
                        del buffer[:-1]
                    break

                end = buffer.find(b"\xff\xd9", start + 2)
                if end < 0:
                    if start > 0:
                        del buffer[:start]
                    if len(buffer) > 4 * 1024 * 1024:
                        buffer.clear()
                    break

                jpeg = bytes(buffer[start:end + 2])
                del buffer[:end + 2]
                self._publish(jpeg)

    def latest(self, timeout: float) -> CameraFrame | None:
        deadline = time.perf_counter() + timeout
        while True:
            try:
                received, jpeg = self.frames.get(timeout=max(0, deadline - time.perf_counter()))
            except queue.Empty:
                return None
            while True:
                try:
                    received, jpeg = self.frames.get_nowait()
                except queue.Empty:
                    break
            try:
                image = Image.open(io.BytesIO(jpeg))
                image.load()
                return CameraFrame(image=image, captured_at=received)
            except (OSError, ValueError):
                if time.perf_counter() >= deadline:
                    return None

    def failed(self) -> bool:
        return self.process is not None and self.process.poll() is not None

    def failure_reason(self) -> str:
        """Return the useful tail of rpicam-vid's error output after a failure."""
        if self._stderr_thread:
            self._stderr_thread.join(timeout=0.2)
        return " | ".join(list(self._errors)[-3:])

    def close(self) -> None:
        self.stop_event.set()
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=3)
        if self.reader_thread is not None:
            self.reader_thread.join(timeout=1)
        if self._stderr_thread:
            self._stderr_thread.join(timeout=1)
        if self.process is not None:
            if self.process.stdout is not None:
                self.process.stdout.close()
            if self.process.stderr is not None:
                self.process.stderr.close()
